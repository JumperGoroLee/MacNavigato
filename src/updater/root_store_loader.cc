#include "macnavigato/updater/root_store_loader.h"

#include <openssl/bio.h>
#include <openssl/pem.h>
#include <openssl/sha.h>
#include <openssl/x509.h>

#include "base/base64.h"
#include "base/json/json_reader.h"
#include "base/strings/string_number_conversions.h"
#include "crypto/sha256.h"
#include "macnavigato/updater/signature_verifier.h"

namespace macnavigato {

// static
RootStoreLoader& RootStoreLoader::GetInstance() {
  return *base::Singleton<RootStoreLoader>::get();
}

base::ScopedCFTypeRef<CFArrayRef> RootStoreLoader::anchor_certificates() const {
  base::AutoLock auto_lock(lock_);
  return anchors_;
}

bool RootStoreLoader::Reload(const base::FilePath& pem_path,
                             const base::FilePath& manifest_path) {
  std::string manifest_bytes;
  std::string pem_bytes;
  if (!base::ReadFileToString(manifest_path, &manifest_bytes) ||
      !base::ReadFileToString(pem_path, &pem_bytes)) {
    return false;
  }

  auto parsed = base::JSONReader::Read(manifest_bytes);
  if (!parsed || !parsed->is_dict())
    return false;
  const base::Value::Dict& dict = parsed->GetDict();

  // Le manifeste contient l'empreinte SHA-256 de sa représentation canonique
  // (scripts/common.py::canonical_digest). La signature Ed25519 porte sur ces
  // 32 octets : aucune canonicalisation JSON côté C++ n'est nécessaire.
  const std::string* signature = dict.FindString("signature");
  const std::string* digest_hex = dict.FindString("canonical_payload_sha256");
  if (!signature || signature->empty() || !digest_hex ||
      digest_hex->size() != SHA256_DIGEST_LENGTH * 2) {
    return false;  // Manifeste non signé ou incomplet : refus de charger
  }

  uint8_t digest[SHA256_DIGEST_LENGTH];
  std::string signature_bytes;
  if (!base::HexStringToArray(*digest_hex, digest) ||
      !base::Base64Decode(*signature, &signature_bytes) ||
      signature_bytes.size() != 64 ||
      !VerifyEd25519Signature(kUpdateSigningPublicKey, digest,
                              reinterpret_cast<const uint8_t*>(signature_bytes.data()))) {
    return false;
  }

  const base::Value::Dict* files = dict.FindDict("files");
  const base::Value::Dict* roots_entry = files ? files->FindDict("roots.pem") : nullptr;
  const std::string* expected_sha256 = roots_entry ? roots_entry->FindString("sha256") : nullptr;
  if (!expected_sha256)
    return false;
  if (crypto::SHA256HashString(pem_bytes) != *expected_sha256)
    return false;

  bssl::UniquePtr<BIO> bio(BIO_new_mem_buf(pem_bytes.data(),
                                           static_cast<int>(pem_bytes.size())));
  if (!bio)
    return false;

  base::ScopedCFTypeRef<CFMutableArrayRef> new_anchors(
      CFArrayCreateMutable(kCFAllocatorDefault, 0, &kCFTypeArrayCallBacks));
  if (!new_anchors)
    return false;

  while (true) {
    bssl::UniquePtr<X509> cert(PEM_read_bio_X509(bio.get(), nullptr, nullptr, nullptr));
    if (!cert)
      break;
    uint8_t* der = nullptr;
    int der_len = i2d_X509(cert.get(), &der);
    if (der_len <= 0)
      return false;
    base::ScopedCFTypeRef<CFDataRef> data(CFDataCreate(kCFAllocatorDefault, der, der_len));
    OPENSSL_free(der);
    if (!data)
      return false;
    base::ScopedCFTypeRef<SecCertificateRef> sec_cert(
        SecCertificateCreateWithData(kCFAllocatorDefault, data.get()));
    if (!sec_cert)
      return false;
    CFArrayAppendValue(new_anchors.get(), sec_cert.get());
  }

  if (CFArrayGetCount(new_anchors.get()) == 0)
    return false;  // Ne jamais remplacer un magasin valide par un magasin vide

  base::AutoLock auto_lock(lock_);
  anchors_ = base::ScopedCFTypeRef<CFArrayRef>(
      CFArrayCreateCopy(kCFAllocatorDefault, new_anchors.get()));
  return anchors_ != nullptr;
}

}  // namespace macnavigato
