# SHA-256 manifest for one synthetic evidence package.
#
# Denies an artifact with no sha256, a sha256 that is not 64 hexadecimal
# characters, or a manifest with no signature block. The block is the object
# the design says a KMS asymmetric key (ECC P-256, ECDSA SHA-256) will fill
# in. This package does not verify signature bytes and it does not call KMS.
# Digests in fixtures are sha256 of labeled synthetic strings, not secrets.

package itgc.manifest

import rego.v1

deny contains msg if {
	not artifacts_listed
	msg := "manifest: artifacts list is missing"
}

deny contains msg if {
	is_array(input.artifacts)
	some artifact in input.artifacts
	not sha256_ok(object.get(artifact, "sha256", ""))
	msg := sprintf(
		"manifest: %s sha256 is missing or not 64 hex characters",
		[artifact_label(artifact)],
	)
}

deny contains msg if {
	not signature_present
	msg := "manifest: signature block is missing"
}

# `not is_array(input.artifacts)` does not succeed when the field is absent:
# the built-in call is undefined, and negation of undefined is not true.
artifacts_listed if is_array(input.artifacts)

sha256_ok(value) if {
	is_string(value)
	regex.match(`^[0-9a-fA-F]{64}$`, value)
}

signature_present if {
	block := input.signature
	is_object(block)
	is_string(block.algorithm)
	block.algorithm != ""
	is_string(block.value)
	block.value != ""
}

artifact_label(artifact) := path if {
	path := artifact.path
	is_string(path)
	path != ""
} else := "artifact"
