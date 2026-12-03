package itgc.ipe_test

import data.itgc.ipe
import rego.v1

clean := {
	"record_type": "ipe",
	"id": "IPE-02-01",
	"query_id": "Q-IPE-02-01",
	"row_count": 48,
	"completeness_check": true,
	"accuracy_check": true,
}

test_complete_ipe_is_allowed if {
	count(ipe.deny) == 0 with input as clean
}

test_zero_row_count_is_allowed if {
	count(ipe.deny) == 0 with input as object.union(clean, {"row_count": 0})
}

test_missing_completeness_check_is_denied if {
	msgs := ipe.deny with input as object.remove(clean, {"completeness_check"})
	count(msgs) == 1
	some msg in msgs
	contains(msg, "completeness check")
}

test_false_completeness_check_is_denied if {
	msgs := ipe.deny with input as object.union(clean, {"completeness_check": false})
	some msg in msgs
	contains(msg, "completeness check")
}

test_missing_accuracy_check_is_denied if {
	msgs := ipe.deny with input as object.remove(clean, {"accuracy_check"})
	some msg in msgs
	contains(msg, "accuracy check")
}

test_false_accuracy_check_is_denied if {
	msgs := ipe.deny with input as object.union(clean, {"accuracy_check": false})
	some msg in msgs
	contains(msg, "accuracy check")
}

test_missing_query_id_is_denied if {
	msgs := ipe.deny with input as object.remove(clean, {"query_id"})
	some msg in msgs
	contains(msg, "query id")
}

test_blank_query_id_is_denied if {
	msgs := ipe.deny with input as object.union(clean, {"query_id": ""})
	some msg in msgs
	contains(msg, "query id")
}

test_missing_row_count_is_denied if {
	msgs := ipe.deny with input as object.remove(clean, {"row_count"})
	some msg in msgs
	contains(msg, "row count")
}

test_negative_row_count_is_denied if {
	msgs := ipe.deny with input as object.union(clean, {"row_count": -1})
	some msg in msgs
	contains(msg, "row count")
}

test_string_row_count_is_denied if {
	msgs := ipe.deny with input as object.union(clean, {"row_count": "48"})
	some msg in msgs
	contains(msg, "row count")
}

test_missing_id_uses_a_generic_label if {
	msgs := ipe.deny with input as object.remove(object.remove(clean, {"id"}), {"query_id"})
	some msg in msgs
	contains(msg, "IPE: record is missing a query id")
}
