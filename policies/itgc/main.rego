# Entrypoint for one synthetic evidence fixture.
#
#   opa eval --format raw -d policies -i fixture.json 'count(data.itgc.deny)'
#
# record_type selects the package. A change fixture is not also judged as an
# IPE record. CloudFormation checks (Object Lock on the evidence bucket,
# read-only collector roles, no Resource '*', Project tag on every resource)
# are not in this package. Those are planned with the CDK app. See
# docs/adr/0003-opa-rego-policies.md.

package itgc

import data.itgc.change_management
import data.itgc.ipe
import data.itgc.manifest
import data.itgc.sampling
import rego.v1

deny contains msg if {
	input.record_type == "change_management"
	some msg in change_management.deny
}

deny contains msg if {
	input.record_type == "ipe"
	some msg in ipe.deny
}

deny contains msg if {
	input.record_type == "manifest"
	some msg in manifest.deny
}

deny contains msg if {
	input.record_type == "sampling"
	some msg in sampling.deny
}

deny contains msg if {
	not known_record_type
	msg := sprintf("record_type: unsupported evidence record %s", [record_type_label])
}

record_type_label := input.record_type if is_string(input.record_type)

else := "<missing>"

known_record_type if input.record_type == "change_management"

known_record_type if input.record_type == "ipe"

known_record_type if input.record_type == "manifest"

known_record_type if input.record_type == "sampling"
