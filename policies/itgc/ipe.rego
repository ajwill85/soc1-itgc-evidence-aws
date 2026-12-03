# IPE for one synthetic information-produced-by-the-entity record.
#
# Denies a record that does not show a passed completeness check, a passed
# accuracy check, a query id, and a row count. A check counts only when the
# field is true. A row count is a number greater than or equal to zero
# (zero is a count; it is not "missing"). This package does not query Athena
# and it does not tie a report to a source system.

package itgc.ipe

import rego.v1

deny contains msg if {
	not check_passed("completeness_check")
	msg := sprintf("IPE: %s is missing a completeness check", [ipe_label])
}

deny contains msg if {
	not check_passed("accuracy_check")
	msg := sprintf("IPE: %s is missing an accuracy check", [ipe_label])
}

deny contains msg if {
	not query_id_present
	msg := sprintf("IPE: %s is missing a query id", [ipe_label])
}

deny contains msg if {
	not row_count_present
	msg := sprintf("IPE: %s is missing a row count", [ipe_label])
}

check_passed(field) if input[field] == true

query_id_present if {
	is_string(input.query_id)
	input.query_id != ""
}

row_count_present if {
	is_number(input.row_count)
	input.row_count >= 0
}

ipe_label := input.id if {
	is_string(input.id)
	input.id != ""
} else := "record"
