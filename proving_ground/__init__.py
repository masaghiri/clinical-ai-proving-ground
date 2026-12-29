"""Clinical AI Proving Ground: test an AI tool against a reference standard."""
from .dyad import DyadResult, dyad_study
from .judge import (Grade, JudgeAgreement, cluster_bootstrap, judge_vs_expert, ollama_judge, parse_grade,
                    weighted_kappa)
from .metrics import (PairedComparison, Proportion, accuracy, binary_metrics, brier_score, calibration_table,
                      cohen_kappa, confusion_matrix, mcnemar_exact, wilson)
from .monitoring import GroupCheck, drift_check, site_check
from .report import evaluation_report

__all__ = ["DyadResult", "Grade", "GroupCheck", "JudgeAgreement", "PairedComparison", "Proportion", "accuracy",
           "binary_metrics", "brier_score", "calibration_table", "cluster_bootstrap", "cohen_kappa",
           "confusion_matrix", "drift_check", "dyad_study", "evaluation_report", "judge_vs_expert", "mcnemar_exact",
           "ollama_judge", "parse_grade", "site_check", "weighted_kappa", "wilson"]
__version__ = "0.3.0"
