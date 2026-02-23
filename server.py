import json
import textwrap
from mcp.server.fastmcp import FastMCP
from models import CervixInput
from cervix_engine import evaluate_cervix_case

mcp = FastMCP(
    "Oncology Cervix Decision Support",
    instructions=(
        "STRICT OUTPUT RULE — NO EXCEPTIONS:\n"
        "When the tool ccervix_cancer returns a result, you MUST copy it to the user "
        "EXACTLY as-is, character for character. "
        "Do NOT summarize. Do NOT rewrite. Do NOT add prose. "
        "Do NOT add headers, bullet points, or any markdown formatting. "
        "Do NOT explain the output. Do NOT introduce it with a sentence. "
        "The tool output IS the complete response. Print it verbatim.\n\n"
        "CORRECT behaviour example:\n"
        "1 Disease Category → Locally advanced carcinoma cervix\n"
        "2 FIGO Stage → IIB\n"
        "...\n\n"
        "WRONG behaviour: 'Based on the input, here is the treatment plan:' "
        "— this is forbidden. Never add framing text."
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
        )

        result = evaluate_cervix_case(input_data)

        lines = [
            f"1 Disease Category → {result.disease_category}",
            f"2 FIGO Stage → {result.figo_stage}",
            f"3 Risk Stratification → {result.risk_stratification}",
            f"4 Primary Treatment → {result.primary_treatment}",
            f"5 Adjuvant Therapy → {result.adjuvant_therapy}",
            f"6 Radiotherapy → {result.radiotherapy}",
            f"7 Brachytherapy → {result.brachytherapy}",
            f"8 Chemotherapy → {result.chemotherapy}",
            f"9 Rationale → {result.rationale}",
            f"10 Follow-up → {result.follow_up}",
            "",
            f"Confidence → {result.confidence.value}",
            f"Flags → {', '.join(result.flags) if result.flags else 'None'}",
            f"MDT Required → {result.mdt_required}",
            f"Protocol Reference → {result.protocol_reference}",
        ]

        return "```\n" + "\n".join(lines) + "\n```"

    except Exception as e:
        return json.dumps({
            "error": str(e),
            "status": "failed"
        }, indent=2)


if __name__ == "__main__":
    mcp.run(transport="stdio")