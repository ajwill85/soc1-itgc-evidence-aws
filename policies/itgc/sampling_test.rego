package itgc.sampling_test

import data.itgc.sampling
import rego.v1

test_table_matches_the_illustrative_floors if {
	sampling.minimums.annual == 1
	sampling.minimums.quarterly == 2
	sampling.minimums.monthly == 2
	sampling.minimums.weekly == 5
	sampling.minimums.daily == 25
	sampling.minimums.multiple_times_per_day == 25
	contains(data.data.notes, "Not a professional standard")
}

test_each_frequency_at_the_floor_is_allowed if {
	some frequency, floor in sampling.minimums
	count(sampling.deny) == 0 with input as {
		"record_type": "sampling",
		"control_id": "CO-02",
		"frequency": frequency,
		"sample_size": floor,
	}
}

test_each_frequency_one_below_the_floor_is_denied if {
	some frequency, floor in sampling.minimums
	msgs := sampling.deny with input as {
		"record_type": "sampling",
		"control_id": "CO-02",
		"frequency": frequency,
		"sample_size": floor - 1,
	}
	count(msgs) == 1
	some msg in msgs
	contains(msg, "below the illustrative minimum")
}

test_sample_above_the_daily_floor_is_allowed if {
	count(sampling.deny) == 0 with input as {
		"control_id": "CO-02",
		"frequency": "daily",
		"sample_size": 40,
	}
}

test_unknown_frequency_is_denied if {
	msgs := sampling.deny with input as {
		"control_id": "CO-02",
		"frequency": "hourly",
		"sample_size": 100,
	}
	count(msgs) == 1
}

test_string_sample_size_is_denied if {
	count(sampling.deny) == 1 with input as {
		"control_id": "CO-02",
		"frequency": "weekly",
		"sample_size": "5",
	}
}

test_missing_control_id_uses_a_generic_label if {
	msgs := sampling.deny with input as {"frequency": "annual", "sample_size": 0}
	some msg in msgs
	startswith(msg, "sampling: control ")
}
