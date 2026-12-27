#ifndef MACNAVIGATO_UPDATER_ROOT_STORE_LOADER_H_
#define MACNAVIGATO_UPDATER_ROOT_STORE_LOADER_H_

#include "base/files/file_path.h"
#include "base/lock.h"
#include "base/mac/scoped_cftyperef.h"
#include "base/singleton.h"

#include <CoreFoundation/CoreFoundation.h>
#include <Security/Security.h>

namespace macnavigato {

// Charge le magasin de racines embarqué (Chrome Root Store), vérifie sa signature,
// et expose un CFArrayRef de SecCertificateRef à injecter dans SecTrust via
// SecTrustSetAnchorCertificates(..., false) pour macOS <= 10.11.
class RootStoreLoader {
 public:
  static RootStoreLoader& GetInstance();

  // Recharge atomiquement les ancres depuis |pem_path| après vérification de
  // |manifest_path| (signature Ed25519 + empreinte SHA-256 du PEM).
  // En cas d'échec, les ancres précédentes restent actives (rollback).
  bool Reload(const base::FilePath& pem_path, const base::FilePath& manifest_path);

  // Peut être nullptr si aucun chargement n'a réussi.
  base::ScopedCFTypeRef<CFArrayRef> anchor_certificates() const;

 private:
  RootStoreLoader() = default;
  friend struct base::DefaultSingletonTraits<RootStoreLoader>;

  mutable base::Lock lock_;
  base::ScopedCFTypeRef<CFArrayRef> anchors_;

  DISALLOW_COPY_AND_ASSIGN(RootStoreLoader);
};

}  // namespace macnavigato

#endif  // MACNAVIGATO_UPDATER_ROOT_STORE_LOADER_H_
