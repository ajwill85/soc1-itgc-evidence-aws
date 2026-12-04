package itgc.manifest_test

import data.itgc.manifest
import rego.v1

# sha256 of the utf-8 string "coaming-synthetic-ipe-02-01". Not a secret.
digest := "19ed28f589aa90fa5ba8b584a5aa897b682d5105c81456151ceb6ee5d7602e38"

clean := {
	"record_type": "manifest",
	"artifacts": [{
		"path": "evidence/ipe-02-01.json",
		"sha256": digest,
		"synthetic_preimage": "coaming-synthetic-ipe-02-01",
	}],
	"signature": {
		"algorithm": "ECDSA-SHA-256",
		"key_id": "arn:aws:kms:us-east-1:111111111117:key/00000000-0000-0000-0000-000000000001",
		"value": "synthetic-signature-placeholder",
	},
}

test_signed_manifest_is_allowed if {
	count(manifest.deny) == 0 with input as clean
}

test_uppercase_sha256_is_allowed if {
	artifact := object.union(clean.artifacts[0], {"sha256": upper(digest)})
	count(manifest.deny) == 0 with input as object.union(clean, {"artifacts": [artifact]})
}

test_empty_artifact_list_with_a_signature_is_allowed if {
	count(manifest.deny) == 0 with input as object.union(clean, {"artifacts": []})
}

test_missing_artifacts_list_is_denied if {
	msgs := manifest.deny with input as object.remove(clean, {"artifacts"})
	some msg in msgs
	contains(msg, "artifacts list is missing")
}

test_artifact_without_sha256_is_denied if {
	artifact := object.remove(clean.artifacts[0], {"sha256"})
	msgs := manifest.deny with input as object.union(clean, {"artifacts": [artifact]})
	some msg in msgs
	contains(msg, "sha256 is missing or not 64 hex characters")
	contains(msg, "evidence/ipe-02-01.json")
}

test_short_sha256_is_denied if {
	artifact := object.union(clean.artifacts[0], {"sha256": substring(digest, 0, 63)})
	msgs := manifest.deny with input as object.union(clean, {"artifacts": [artifact]})
	some msg in msgs
	contains(msg, "not 64 hex characters")
}

test_non_hex_sha256_is_denied if {
	artifact := object.union(clean.artifacts[0], {"sha256": "not-a-sha256"})
	msgs := manifest.deny with input as object.union(clean, {"artifacts": [artifact]})
	some msg in msgs
	contains(msg, "not 64 hex characters")
}

test_artifact_without_a_path_uses_a_generic_label if {
	artifact := object.remove(object.union(clean.artifacts[0], {"sha256": "abcd"}), {"path"})
	msgs := manifest.deny with input as object.union(clean, {"artifacts": [artifact]})
	some msg in msgs
	contains(msg, "manifest: artifact sha256")
}

test_missing_signature_block_is_denied if {
	msgs := manifest.deny with input as object.remove(clean, {"signature"})
	some msg in msgs
	contains(msg, "signature block is missing")
}

# object.union deep-merges objects, so replacing signature requires removing it
# first. json.unmarshal("{}") is an empty object; a Rego {} is an empty set.
test_empty_signature_object_is_denied if {
	base := object.remove(clean, {"signature"})
	msgs := manifest.deny with input as object.union(base, {"signature": json.unmarshal("{}")})
	some msg in msgs
	contains(msg, "signature block is missing")
}

test_blank_signature_value_is_denied if {
	msgs := manifest.deny with input as object.union(clean, {"signature": object.union(clean.signature, {"value": ""})})
	some msg in msgs
	contains(msg, "signature block is missing")
}

test_blank_signature_algorithm_is_denied if {
	msgs := manifest.deny with input as object.union(clean, {"signature": object.union(clean.signature, {"algorithm": ""})})
	some msg in msgs
	contains(msg, "signature block is missing")
}
