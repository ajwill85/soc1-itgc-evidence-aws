# Illustrative minimum sample size by how often a control operates.
#
# Figures in this shape are commonly cited in IT audit practice as a starting
# point for a test of controls: annual 1, quarterly 2, monthly 2-5, weekly 5,
# daily 20-25, and multiple times per day 25-60. This is not a professional
# standard, not an AICPA or PCAOB requirement, and not a sample-size conclusion
# for Coaming, Inc. Where that guidance gives a range, policies/data/sampling.json
# uses one floor: monthly 2, daily 25, and multiple times per day 25.
#
# CO-02 still documents its own design rule, including daily: 15 and
# many_times_per_day: 25. This policy does not rewrite that control file.
# No population has been selected here, and no exception rate has been calculated.
#
# OPA merges a JSON file into its directory path, so policies/data/sampling.json
# is data.data (the filename is not a key). Keep that directory to this one file.

package itgc.sampling

import rego.v1

minimums := data.data.minimums

deny contains msg if {
	not meets_minimum
	msg := sprintf(
		"sampling: %s sample size %v is below the illustrative minimum for %v",
		[control_label, input.sample_size, input.frequency],
	)
}

meets_minimum if {
	floor := minimums[input.frequency]
	is_number(floor)
	is_number(input.sample_size)
	input.sample_size >= floor
}

control_label := input.control_id if {
	is_string(input.control_id)
	input.control_id != ""
} else := "control"
