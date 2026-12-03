package itgc.change_management_test

import data.itgc.change_management
import rego.v1

clean := {
	"record_type": "change_management",
	"change_id": "CHG-1001",
	"author": "role:change-author",
	"approver": "role:engineering-manager",
	"approved_at": "2026-06-01T15:04:00Z",
	"deployed_at": "2026-06-01T16:10:00Z",
	"emergency": false,
	"post_implementation_review": null,
}

test_standard_change_is_allowed if {
	count(change_management.deny) == 0 with input as clean
}

test_same_author_and_approver_is_denied if {
	msgs := change_management.deny with input as object.union(clean, {
		"author": "role:change-author",
		"approver": "role:change-author",
	})
	some msg in msgs
	contains(msg, "are the same")
}

test_missing_approver_is_denied if {
	msgs := change_management.deny with input as object.remove(clean, {"approver"})
	some msg in msgs
	contains(msg, "must both be present")
}

test_blank_author_is_denied if {
	msgs := change_management.deny with input as object.union(clean, {"author": ""})
	some msg in msgs
	contains(msg, "must both be present")
}

test_deploy_before_approval_is_denied if {
	msgs := change_management.deny with input as object.union(clean, {
		"approved_at": "2026-06-01T16:10:00Z",
		"deployed_at": "2026-06-01T15:04:00Z",
	})
	some msg in msgs
	contains(msg, "deployed before it was approved")
}

test_deploy_at_the_approval_timestamp_is_denied if {
	msgs := change_management.deny with input as object.union(clean, {
		"approved_at": "2026-06-01T16:10:00Z",
		"deployed_at": "2026-06-01T16:10:00Z",
	})
	some msg in msgs
	contains(msg, "deployed before it was approved")
}

test_unparseable_approval_timestamp_is_denied if {
	msgs := change_management.deny with input as object.union(clean, {"approved_at": "not-a-timestamp"})
	some msg in msgs
	contains(msg, "deployed before it was approved")
}

test_not_yet_deployed_skips_the_ordering_rule if {
	msgs := change_management.deny with input as object.remove(clean, {"deployed_at"})
	every msg in msgs {
		not contains(msg, "deployed before")
	}
}

test_emergency_without_review_is_denied if {
	msgs := change_management.deny with input as object.union(clean, {
		"change_id": "CHG-2003",
		"emergency": true,
		"post_implementation_review": null,
	})
	some msg in msgs
	contains(msg, "post-implementation review")
}

test_emergency_reviewed_by_the_author_is_denied if {
	msgs := change_management.deny with input as object.union(clean, {
		"emergency": true,
		"post_implementation_review": {
			"reviewer": "role:change-author",
			"reviewed_at": "2026-06-02T13:00:00Z",
		},
	})
	some msg in msgs
	contains(msg, "post-implementation review")
}

test_emergency_with_an_independent_review_is_allowed if {
	count(change_management.deny) == 0 with input as object.union(clean, {
		"change_id": "CHG-1002",
		"emergency": true,
		"post_implementation_review": {
			"reviewer": "role:change-advisory-chair",
			"reviewed_at": "2026-06-02T13:00:00Z",
		},
	})
}

test_blank_reviewer_is_denied if {
	msgs := change_management.deny with input as object.union(clean, {
		"emergency": true,
		"post_implementation_review": {"reviewer": ""},
	})
	some msg in msgs
	contains(msg, "post-implementation review")
}

test_missing_change_id_uses_a_generic_label if {
	msgs := change_management.deny with input as object.remove(object.union(clean, {"emergency": true}), {"change_id"})
	some msg in msgs
	contains(msg, "emergency: change has")
}
