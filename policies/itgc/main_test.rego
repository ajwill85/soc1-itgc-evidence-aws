package itgc_test

import data.itgc
import rego.v1

change_ok := {
	"record_type": "change_management",
	"change_id": "CHG-1001",
	"author": "role:change-author",
	"approver": "role:engineering-manager",
	"approved_at": "2026-06-01T15:04:00Z",
	"deployed_at": "2026-06-01T16:10:00Z",
	"emergency": false,
}

ipe_ok := {
	"record_type": "ipe",
	"id": "IPE-02-01",
	"query_id": "Q-IPE-02-01",
	"row_count": 48,
	"completeness_check": true,
	"accuracy_check": true,
}

manifest_ok := {
	"record_type": "manifest",
	"artifacts": [{
		"path": "evidence/ipe-02-01.json",
		"sha256": "19ed28f589aa90fa5ba8b584a5aa897b682d5105c81456151ceb6ee5d7602e38",
	}],
	"signature": {"algorithm": "ECDSA-SHA-256", "value": "synthetic-signature-placeholder"},
}

sampling_ok := {
	"record_type": "sampling",
	"control_id": "CO-02",
	"frequency": "daily",
	"sample_size": 25,
}

test_each_clean_record_type_is_allowed if {
	some record in [change_ok, ipe_ok, manifest_ok, sampling_ok]
	count(itgc.deny) == 0 with input as record
}

test_change_violation_stays_in_the_change_package if {
	msgs := itgc.deny with input as object.union(change_ok, {"author": "role:change-author", "approver": "role:change-author"})
	count(msgs) > 0
	every msg in msgs {
		startswith(msg, "CO-02")
	}
}

test_ipe_violation_is_surfaced if {
	msgs := itgc.deny with input as object.remove(ipe_ok, {"query_id"})
	some msg in msgs
	contains(msg, "query id")
}

test_manifest_violation_is_surfaced if {
	msgs := itgc.deny with input as object.remove(manifest_ok, {"signature"})
	some msg in msgs
	contains(msg, "signature block is missing")
}

test_sampling_violation_is_surfaced if {
	msgs := itgc.deny with input as object.union(sampling_ok, {"sample_size": 1})
	some msg in msgs
	contains(msg, "illustrative minimum")
}

test_unknown_record_type_is_denied if {
	msgs := itgc.deny with input as {"record_type": "cloudtrail"}
	count(msgs) == 1
	some msg in msgs
	contains(msg, "unsupported evidence record")
}

test_missing_record_type_is_denied if {
	msgs := itgc.deny with input as {}
	count(msgs) == 1
	some msg in msgs
	startswith(msg, "record_type:")
}
