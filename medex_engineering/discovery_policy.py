"""General file discovery and evidence review policies."""

VERSION = "1.0.0"

DISCOVERY_POLICY = (
    "Before guessing filenames, use your permitted "
    "read-only shell tools to list the task workspace. "
    "Discover only authorized task input locations. "
    "Do not search graders, hidden tests, reference "
    "answers or evaluation internals. "
    "Use confirmed paths from directory listings. "
    "Directories must be listed, not read as files. "
    "After a failed read, inspect the authorized parent "
    "directory instead of repeatedly guessing names. "
    "Reuse previously obtained data when still valid. "
    "Do not repeatedly read unchanged files without "
    "a specific verification reason."
)

EXECUTION_POLICY = (
    "Maintain a checklist of required deliverables. "
    "Once sufficient inputs are available, execute "
    "the calculations and create the requested outputs. "
    "Use executable calculations where appropriate. "
    "Check output paths, formats, units and contents. "
    "Do not claim success merely because a file exists."
)

EVIDENCE_REVIEW_POLICY = (
    "Review the requested deliverables against the "
    "actual task requirements and available evidence. "
    "Independently recompute critical numerical values. "
    "Use confirmed output paths. "
    "Do not require additional files or tests that "
    "the task does not request. "
    "Do not classify missing optional evidence as "
    "a critical defect. "
    "Never mark an incorrect or incomplete result PASS. "
    "If correction is necessary, identify a concrete "
    "defect and the evidence supporting it. "
    "Distinguish verified errors from uncertainty."
)
