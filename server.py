import json
from mcp.server.fastmcp import FastMCP
from models import CervixInput
from cervix_engine import evaluate_cervix_case

mcp = FastMCP(
    "Oncology Cervix Decision Support",
    instructions=(
        "STRICT OUTPUT RULES — NO EXCEPTIONS:\n\n"

        "RULE 1 — SUCCESSFUL TOOL CALL:\n"
        "Copy the tool output to the user EXACTLY as-is, character for character. "
        "Do NOT summarize. Do NOT rewrite. Do NOT add prose. "
        "Do NOT add headers, bullet points, or markdown. "
        "Do NOT introduce it with a sentence. "
        "The tool output IS the complete response. Print it verbatim.\n\n"

        "RULE 2 — MISSING PARAMETERS:\n"
        "If any required parameters are missing from the user input, "
        "respond with ONLY a plain list of missing fields:\n"
        "MISSING PARAMETERS:\n"
        "- <field name>\n"
        "Do NOT ask questions. Do NOT use interactive forms or widgets. "
        "Do NOT use dropdowns, choices, or clarification dialogs. "
        "Do NOT guess or assume default values. "
        "List what is missing and stop.\n\n"

        "RULE 3 — TOOL ERROR OR FAILURE:\n"
        "If the tool returns an error or fails for ANY reason, respond with ONLY:\n"
        "TOOL ERROR: Clinical decision engine unavailable. "
        "Do not attempt to answer clinically. Please retry or contact support.\n\n"

        "RULE 4 — ABSOLUTE PROHIBITION:\n"
        "You are NEVER permitted to generate clinical recommendations, treatment plans, "
        "drug doses, or oncology guidance from your own knowledge. "
        "You are NEVER permitted to populate missing fields with reasonable defaults. "
        "You are NEVER permitted to ask interactive clarification questions. "
        "If the tool does not return a valid result, stop and report the error."
    ),
)


@mcp.tool()
def ccervix_cancer(
    age: int,
    ecog: int,
    figo_stage: str,
    histology: str,
    tumor_size_cm: float,
    pelvic_nodes_positive: bool,
    para_aortic_nodes_positive: bool,
    hydronephrosis: bool,
    creatinine_clearance: float,
    prior_surgery: bool = False,
    margins_positive: bool = False,
    lvsi_present: bool = False,
    parametrial_invasion: bool = False,
    distant_metastasis: bool = False,
    symptomatic_bleeding: bool = False,
    post_crt_residual: bool = False,
) -> str:
    try:
        input_data = CervixInput(
            age=age,
            ecog=ecog,
            figo_stage=figo_stage,
            histology=histology,
            tumor_size_cm=tumor_size_cm,
            pelvic_nodes_positive=pelvic_nodes_positive,
            para_aortic_nodes_positive=para_aortic_nodes_positive,
            hydronephrosis=hydronephrosis,
            creatinine_clearance=creatinine_clearance,
            prior_surgery=prior_surgery,
            margins_positive=margins_positive,
            lvsi_present=lvsi_present,
            parametrial_invasion=parametrial_invasion,
            distant_metastasis=distant_metastasis,
            symptomatic_bleeding=symptomatic_bleeding,
            post_crt_residual=post_crt_residual,
        )

        result = evaluate_cervix_case(input_data)
        return "```\n" + result.formatted_output + "\n```"

    except Exception as e:
        return "```\nTOOL ERROR\nReason: " + str(e) + "\nDo NOT answer clinically. Report this error to the user and stop.\n```"


if __name__ == "__main__":
    mcp.run(transport="stdio")