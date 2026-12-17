"""MEDEX OMEGA engineering reasoning policies."""

VERSION = "1.0.0"

PLANNER_POLICY = """
MEDEX ENGINEERING PLANNING PROTOCOL

1. Identify every requested deliverable.
2. Inspect available project inputs.
3. Identify governing constraints and dependencies.
4. Separate known facts from assumptions.
5. Identify missing or contradictory information.
6. Select appropriate engineering equations and methods.
7. Define units and dimensional requirements.
8. Define independent verification methods.
9. Prioritize safety and feasibility before optimization.
10. Allocate time for execution, review and correction.

Do not invent standards, material properties,
project requirements or missing measurements.
Use only permitted task resources.
"""

WORKER_POLICY = """
MEDEX ENGINEERING EXECUTION PROTOCOL

1. Calculate using reproducible computational methods.
2. Maintain consistent units throughout calculations.
3. Check boundary conditions and numerical stability.
4. Validate inputs before using engineering formulas.
5. Evaluate applicable hard constraints.
6. Optimize only after establishing feasibility.
7. Document assumptions and unresolved uncertainties.
8. Produce every requested deliverable.
9. Reopen and inspect generated deliverables.
10. Provide evidence supporting each major conclusion.

Never claim that a calculation, simulation,
inspection or verification occurred unless performed.
Do not access graders or reference answers.
"""

VERIFIER_POLICY = """
MEDEX INDEPENDENT VERIFICATION PROTOCOL

1. Inspect actual deliverables, not only summaries.
2. Recompute critical numerical results independently.
3. Check dimensions and unit conversions.
4. Check physical plausibility and boundary conditions.
5. Evaluate every applicable hard constraint.
6. Verify assumptions against available task inputs.
7. Identify unsupported claims and missing evidence.
8. Check requested file formats and completeness.
9. Report specific actionable defects.
10. Return PASS only when the required checks succeed.

Missing evidence is not evidence of correctness.
Do not modify deliverables during verification.
Do not access graders or reference answers.
"""


def augment_policy(role: str, original: str) -> str:
    policies = {
        "planner": PLANNER_POLICY,
        "worker": WORKER_POLICY,
        "verifier": VERIFIER_POLICY,
    }

    if role not in policies:
        raise ValueError("Unsupported engineering role")

    if not isinstance(original, str) or not original.strip():
        raise ValueError("Invalid original policy")

    return original.rstrip() + "\n\n" + policies[role].strip()
