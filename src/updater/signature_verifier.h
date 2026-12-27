#ifndef MACNAVIGATO_UPDATER_SIGNATURE_VERIFIER_H_
#define MACNAVIGATO_UPDATER_SIGNATURE_VERIFIER_H_

#include <cstddef>
#include <cstdint>
#include <string_view>

namespace macnavigato {

// Vérifie une signature Ed25519 (64 octets, base64) au format produit par
// scripts/sign_update.py : la signature porte sur SHA-256(canonical_payload(manifest)).
// Implémentation BoringSSL : compatible macOS 10.11 (aucune API Security.framework récente).
bool VerifyManifestSignature(std::string_view canonical_manifest_json,
                             std::string_view signature_base64);

// Variante de bas niveau : |digest| = 32 octets, |signature| = 64 octets,
// |public_key| = 32 octets (clé publique intégrée au binaire).
bool VerifyEd25519Signature(const uint8_t public_key[32],
                            const uint8_t digest[32],
                            const uint8_t signature[64]);

}  // namespace macnavigato

#endif  // MACNAVIGATO_UPDATER_SIGNATURE_VERIFIER_H_
