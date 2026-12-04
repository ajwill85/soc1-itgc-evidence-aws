# CO-02 change management, evaluated against one synthetic change record.
#
# Denies a change where the author and the approver are missing or are the
# same role, a deployment that is not strictly after the approval timestamp,
# and an emergency change that has no post-implementation review by someone
# other than the author. Role strings are roles, not people. Input is a
# fixture. This package does not call AWS and it is not an operating-effectiveness result.

package itgc.change_management

import rego.v1

deny contains msg if {
	not parties_present
	msg := sprintf("CO-02 SoD: author and approver must both be present on %s", [change_label])
}

deny contains msg if {
	parties_present
	input.author == input.approver
	msg := sprintf("CO-02 SoD: author and approver are the same on %s", [change_label])
}

deny contains msg if {
	is_string(input.deployed_at)
	input.deployed_at != ""
	not approved_before_deploy
	msg := sprintf("CO-02 approval: %s was deployed before it was approved", [change_label])
}

deny contains msg if {
	input.emergency == true
	not valid_post_review
	msg := sprintf(
		"CO-02 emergency: %s has no post-implementation review by someone other than the author",
		[change_label],
	)
}

parties_present if {
	is_string(input.author)
	input.author != ""
	is_string(input.approver)
	input.approver != ""
}

# Approval must be strictly earlier than deploy. An equal timestamp does not
# show that approval happened first. An unparseable timestamp does not either.
approved_before_deploy if {
	is_string(input.approved_at)
	is_string(input.deployed_at)
	approved := time.parse_rfc3339_ns(input.approved_at)
	deployed := time.parse_rfc3339_ns(input.deployed_at)
	approved < deployed
}

valid_post_review if {
	review := input.post_implementation_review
	is_object(review)
	is_string(review.reviewer)
	review.reviewer != ""
	review.reviewer != input.author
}

change_label := input.change_id if {
	is_string(input.change_id)
	input.change_id != ""
} else := "change"
