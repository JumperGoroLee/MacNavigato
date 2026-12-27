// CLÉ DE DÉVELOPPEMENT UNIQUEMENT — ne pas utiliser en production.
// En production, régénérer avec la clé publique du secret CI via :
//   python scripts/sign_update.py --export-public-key <secret.pub> --header ...
#ifndef MACNAVIGATO_SIGNING_PUBLIC_KEY_H_
#define MACNAVIGATO_SIGNING_PUBLIC_KEY_H_

#include <cstdint>

namespace macnavigato {
inline constexpr uint8_t kUpdateSigningPublicKey[32] = {0x08, 0xcd, 0x01, 0x63, 0x39, 0x98, 0x3f, 0x34, 0xa6, 0x75, 0x2b, 0x2c, 0x20, 0xbd, 0xb2, 0x7d, 0xd0, 0xcc, 0x7f, 0x30, 0xd6, 0x80, 0x45, 0x14, 0x6a, 0x97, 0xd0, 0x27, 0x46, 0xee, 0x55, 0x2b};
}  // namespace macnavigato

#endif  // MACNAVIGATO_SIGNING_PUBLIC_KEY_H_
