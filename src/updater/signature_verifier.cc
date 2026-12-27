#include "macnavigato/updater/signature_verifier.h"

#include <openssl/base.h>
#include <openssl/evp.h>
#include <openssl/sha.h>

#include "base/base64.h"
#include "macnavigato/updater/signing_public_key.h"

namespace macnavigato {

bool VerifyEd25519Signature(const uint8_t public_key[32],
                            const uint8_t digest[32],
                            const uint8_t signature[64]) {
  bssl::UniquePtr<EVP_PKEY> pkey(EVP_PKEY_new_raw_public_key(
      EVP_PKEY_ED25519, nullptr, public_key, 32));
  if (!pkey)
    return false;

  bssl::UniquePtr<EVP_MD_CTX> ctx(EVP_MD_CTX_new());
  if (!ctx || EVP_DigestVerifyInit(ctx.get(), nullptr, nullptr, nullptr, pkey.get()) != 1)
    return false;

  // Ed25519 (pur, non pré-haché) : on signe/vérifie les 32 octets du digest
  // canonique calculé par scripts/common.py::canonical_digest().
  return EVP_DigestVerify(ctx.get(), signature, 64, digest, 32) == 1;
}

bool VerifyManifestSignature(std::string_view canonical_manifest_json,
                             std::string_view signature_base64) {
  std::string decoded;
  if (!base::Base64Decode(std::string(signature_base64), &decoded) || decoded.size() != 64)
    return false;

  uint8_t digest[SHA256_DIGEST_LENGTH];
  SHA256(reinterpret_cast<const uint8_t*>(canonical_manifest_json.data()),
         canonical_manifest_json.size(), digest);

  return VerifyEd25519Signature(kUpdateSigningPublicKey, digest,
                                reinterpret_cast<const uint8_t*>(decoded.data()));
}

}  // namespace macnavigato
