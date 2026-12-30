from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_core_retrieval_scripts_exist():
    assert (ROOT / "src" / "data" / "retrieve_eurostat.py").is_file()
    assert (ROOT / "src" / "data" / "retrieve_smard.py").is_file()


def test_research_design_documents_exist():
    assert (ROOT / "docs" / "research_protocol.md").is_file()
    assert (ROOT / "docs" / "scenario_model_design.md").is_file()
    assert (ROOT / "docs" / "data_audit" / "borderstep_parameter_register.md").is_file()
