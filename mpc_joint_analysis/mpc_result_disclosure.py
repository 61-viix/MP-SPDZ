#!/usr/bin/env python3
"""
MPC Result Disclosure Framework
Implements flexible, configurable MPC result disclosure mechanism
"""

import json
import logging
from typing import Dict, List, Any, Optional, Callable
from enum import Enum
from dataclasses import dataclass
from datetime import datetime
import numpy as np

logger = logging.getLogger(__name__)

class DisclosureLevel(Enum):
    """Disclosure level enumeration"""
    NEVER = "never"              # Never disclose
    AGGREGATE_ONLY = "aggregate" # Aggregate statistics only
    STATISTICAL = "statistical"  # Statistical indicators
    BUSINESS_INSIGHTS = "business" # Business insights
    CONDITIONAL = "conditional"   # Conditional disclosure
    ALWAYS = "always"            # Always disclose

class PrivacyRisk(Enum):
    """Privacy risk level"""
    NONE = 0      # No risk
    LOW = 1       # Low risk  
    MEDIUM = 2    # Medium risk
    HIGH = 3      # High risk
    CRITICAL = 4  # Critical risk

@dataclass
class DisclosurePolicy:
    """Disclosure policy configuration"""
    data_type: str
    disclosure_level: DisclosureLevel
    privacy_risk: PrivacyRisk
    business_justification: str
    conditions: Optional[Dict[str, Any]] = None
    noise_parameters: Optional[Dict[str, float]] = None

class MPCResultDisclosure:
    """MPC result disclosure manager"""
    
    def __init__(self, scenario_type: str):
        self.scenario_type = scenario_type
        self.policies = {}
        self.disclosed_results = {}
        self.audit_trail = []
        
        # Initialize scenario-specific disclosure policies
        self._initialize_policies()
    
    def _initialize_policies(self):
        """Initialize disclosure policies"""
        if self.scenario_type == "financial":
            self.policies = self._get_financial_policies()
        elif self.scenario_type == "medical":
            self.policies = self._get_medical_policies()
        else:
            self.policies = self._get_default_policies()
    
    def _get_financial_policies(self) -> Dict[str, DisclosurePolicy]:
        """Disclosure policies for financial scenarios"""
        return {
            "mean_credit_score": DisclosurePolicy(
                data_type="aggregate_statistic",
                disclosure_level=DisclosureLevel.STATISTICAL,
                privacy_risk=PrivacyRisk.LOW,
                business_justification="Banks need to understand overall credit levels to assess systemic risk",
                conditions={"min_sample_size": 100}
            ),
            "credit_score_variance": DisclosurePolicy(
                data_type="aggregate_statistic", 
                disclosure_level=DisclosureLevel.STATISTICAL,
                privacy_risk=PrivacyRisk.LOW,
                business_justification="Understanding credit distribution variance among customer groups"
            ),
            "income_debt_correlation": DisclosurePolicy(
                data_type="correlation_coefficient",
                disclosure_level=DisclosureLevel.BUSINESS_INSIGHTS,
                privacy_risk=PrivacyRisk.LOW,
                business_justification="Identify income-debt ratio correlation patterns for risk modeling"
            ),
            "default_probability_mean": DisclosurePolicy(
                data_type="risk_metric",
                disclosure_level=DisclosureLevel.BUSINESS_INSIGHTS,
                privacy_risk=PrivacyRisk.MEDIUM,
                business_justification="Assess overall default risk levels",
                noise_parameters={"epsilon": 0.1}  # Differential privacy parameters
            ),
            "high_risk_customer_count": DisclosurePolicy(
                data_type="count_statistic",
                disclosure_level=DisclosureLevel.BUSINESS_INSIGHTS,
                privacy_risk=PrivacyRisk.MEDIUM,
                business_justification="Understand high-risk customer scale to formulate risk control strategies",
                conditions={"min_count": 10}  # Avoid small count disclosure
            ),
            "risk_distribution_percentiles": DisclosurePolicy(
                data_type="distribution_metric",
                disclosure_level=DisclosureLevel.STATISTICAL,
                privacy_risk=PrivacyRisk.LOW,
                business_justification="Understand risk distribution percentiles"
            ),
            "regression_coefficients": DisclosurePolicy(
                data_type="model_parameter",
                disclosure_level=DisclosureLevel.BUSINESS_INSIGHTS,
                privacy_risk=PrivacyRisk.MEDIUM,
                business_justification="Key parameters for risk prediction models"
            ),
            "model_r_squared": DisclosurePolicy(
                data_type="model_quality",
                disclosure_level=DisclosureLevel.STATISTICAL,
                privacy_risk=PrivacyRisk.LOW,
                business_justification="Model prediction capability assessment"
            )
        }
    
    def _get_medical_policies(self) -> Dict[str, DisclosurePolicy]:
        """Disclosure policies for medical scenarios"""
        return {
            "patient_count_total": DisclosurePolicy(
                data_type="count_statistic",
                disclosure_level=DisclosureLevel.STATISTICAL,
                privacy_risk=PrivacyRisk.LOW,
                business_justification="Sample size information is necessary for statistical power calculations",
                conditions={"min_count": 50}
            ),
            "age_mean": DisclosurePolicy(
                data_type="demographic_statistic",
                disclosure_level=DisclosureLevel.STATISTICAL,
                privacy_risk=PrivacyRisk.LOW,
                business_justification="Population age baseline is necessary for clinical study standardization"
            ),
            "biomarker_correlation_matrix": DisclosurePolicy(
                data_type="correlation_analysis",
                disclosure_level=DisclosureLevel.BUSINESS_INSIGHTS,
                privacy_risk=PrivacyRisk.LOW,
                business_justification="Biomarker correlation analysis supports disease mechanism research"
            ),
            "treatment_effectiveness_mean": DisclosurePolicy(
                data_type="efficacy_metric",
                disclosure_level=DisclosureLevel.BUSINESS_INSIGHTS,
                privacy_risk=PrivacyRisk.MEDIUM,
                business_justification="Assessment of average treatment effectiveness levels",
                noise_parameters={"epsilon": 0.2}
            ),
            "adverse_event_rate": DisclosurePolicy(
                data_type="safety_metric",
                disclosure_level=DisclosureLevel.CONDITIONAL,
                privacy_risk=PrivacyRisk.HIGH,
                business_justification="Key indicators for safety assessment",
                conditions={"min_events": 5, "regulatory_approval": True}
            ),
            "survival_curve_parameters": DisclosurePolicy(
                data_type="survival_analysis",
                disclosure_level=DisclosureLevel.BUSINESS_INSIGHTS,
                privacy_risk=PrivacyRisk.MEDIUM,
                business_justification="Survival analysis parameters for efficacy evaluation"
            ),
            "subgroup_analysis_results": DisclosurePolicy(
                data_type="subgroup_metric",
                disclosure_level=DisclosureLevel.CONDITIONAL,
                privacy_risk=PrivacyRisk.HIGH,
                business_justification="Subgroup analysis supports precision medicine",
                conditions={"min_subgroup_size": 30}
            )
        }
    
    def _get_default_policies(self) -> Dict[str, DisclosurePolicy]:
        """Default disclosure policies"""
        return {
            "aggregate_statistics": DisclosurePolicy(
                data_type="general_aggregate",
                disclosure_level=DisclosureLevel.STATISTICAL,
                privacy_risk=PrivacyRisk.LOW,
                business_justification="General aggregated statistical information"
            )
        }
    
    def evaluate_disclosure(self, data_key: str, computed_value: Any, 
                          context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Evaluate whether a computed result should be disclosed"""
        
        if data_key not in self.policies:
            logger.warning(f"No disclosure policy found for {data_key}")
            return {"should_disclose": False, "reason": "no_policy"}
        
        policy = self.policies[data_key]
        context = context or {}
        
        # Evaluate disclosure conditions
        evaluation_result = {
            "data_key": data_key,
            "should_disclose": False,
            "disclosure_value": None,
            "privacy_risk": policy.privacy_risk.name,
            "business_justification": policy.business_justification,
            "conditions_met": True,
            "conditions_checked": [],
            "timestamp": datetime.now().isoformat()
        }
        
        # Check conditions
        if policy.conditions:
            for condition_key, condition_value in policy.conditions.items():
                condition_met = self._check_condition(
                    condition_key, condition_value, computed_value, context
                )
                evaluation_result["conditions_checked"].append({
                    "condition": condition_key,
                    "required": condition_value,
                    "met": condition_met
                })
                if not condition_met:
                    evaluation_result["conditions_met"] = False
        
        # Decide whether to disclose based on disclosure level
        if evaluation_result["conditions_met"]:
            if policy.disclosure_level == DisclosureLevel.ALWAYS:
                evaluation_result["should_disclose"] = True
                evaluation_result["disclosure_value"] = computed_value
            elif policy.disclosure_level == DisclosureLevel.NEVER:
                evaluation_result["should_disclose"] = False
            else:
                # Other levels decided based on comprehensive consideration of privacy risk and business needs
                evaluation_result["should_disclose"] = True
                
                # Apply privacy protection techniques
                if policy.noise_parameters:
                    evaluation_result["disclosure_value"] = self._apply_privacy_protection(
                        computed_value, policy.noise_parameters
                    )
                else:
                    evaluation_result["disclosure_value"] = computed_value
        
        # Log audit trail
        self._log_disclosure_decision(evaluation_result)
        
        return evaluation_result
    
    def _check_condition(self, condition_key: str, condition_value: Any, 
                        computed_value: Any, context: Dict[str, Any]) -> bool:
        """Check if disclosure conditions are met"""
        
        if condition_key == "min_sample_size":
            sample_size = context.get("sample_size", 0)
            return sample_size >= condition_value
        
        elif condition_key == "min_count":
            if isinstance(computed_value, (int, float)):
                return computed_value >= condition_value
            return False
        
        elif condition_key == "min_events":
            event_count = context.get("event_count", 0)
            return event_count >= condition_value
        
        elif condition_key == "min_subgroup_size":
            subgroup_size = context.get("subgroup_size", 0)
            return subgroup_size >= condition_value
        
        elif condition_key == "regulatory_approval":
            return context.get("regulatory_approved", False) == condition_value
        
        return True
    
    def _apply_privacy_protection(self, value: Any, 
                                protection_params: Dict[str, float]) -> Any:
        """Apply privacy protection techniques (e.g., differential privacy)"""
        
        if "epsilon" in protection_params:
            # Apply Laplace mechanism differential privacy
            epsilon = protection_params["epsilon"]
            sensitivity = protection_params.get("sensitivity", 1.0)
            
            if isinstance(value, (int, float)):
                # Add Laplace noise
                scale = sensitivity / epsilon
                noise = np.random.laplace(0, scale)
                protected_value = value + noise
                
                logger.info(f"Applied DP noise: original={value}, "
                           f"protected={protected_value}, epsilon={epsilon}")
                
                return protected_value
        
        return value
    
    def _log_disclosure_decision(self, evaluation_result: Dict[str, Any]):
        """Log audit trail of disclosure decisions"""
        audit_entry = {
            "timestamp": evaluation_result["timestamp"],
            "data_key": evaluation_result["data_key"],
            "decision": "disclosed" if evaluation_result["should_disclose"] else "protected",
            "privacy_risk": evaluation_result["privacy_risk"],
            "conditions_met": evaluation_result["conditions_met"],
            "business_justification": evaluation_result["business_justification"]
        }
        
        self.audit_trail.append(audit_entry)
        
        # Log to logger
        logger.info(f"Disclosure decision: {audit_entry}")
    
    def batch_evaluate_results(self, computed_results: Dict[str, Any],
                             context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Batch evaluate disclosure of multiple computed results"""
        
        disclosed_results = {}
        evaluation_summary = {
            "total_computed": len(computed_results),
            "total_disclosed": 0,
            "total_protected": 0,
            "disclosure_decisions": {}
        }
        
        for data_key, computed_value in computed_results.items():
            evaluation = self.evaluate_disclosure(data_key, computed_value, context)
            
            if evaluation["should_disclose"]:
                disclosed_results[data_key] = evaluation["disclosure_value"]
                evaluation_summary["total_disclosed"] += 1
            else:
                evaluation_summary["total_protected"] += 1
            
            evaluation_summary["disclosure_decisions"][data_key] = evaluation
        
        return {
            "disclosed_results": disclosed_results,
            "evaluation_summary": evaluation_summary,
            "audit_trail": self.audit_trail
        }
    
    def generate_disclosure_report(self) -> str:
        """Generate disclosure decision report"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        report = f"""
# MPC Result Disclosure Report

**Generation Time**: {datetime.now().isoformat()}
**Scenario Type**: {self.scenario_type}
**Number of Disclosure Policies**: {len(self.policies)}

## Disclosure Policy Overview

"""
        
        for data_key, policy in self.policies.items():
            report += f"""
### {data_key}
- **Data Type**: {policy.data_type}
- **Disclosure Level**: {policy.disclosure_level.value}
- **Privacy Risk**: {policy.privacy_risk.name}
- **Business Justification**: {policy.business_justification}
"""
            if policy.conditions:
                report += f"- **Disclosure Conditions**: {policy.conditions}\n"
            if policy.noise_parameters:
                report += f"- **Privacy Protection**: {policy.noise_parameters}\n"
        
        report += f"""
## Audit Trail

Total Decision Count: {len(self.audit_trail)}

"""
        
        for entry in self.audit_trail[-10:]:  # Show recent 10 decisions
            report += f"""
### {entry['timestamp']}
- **Data Item**: {entry['data_key']}
- **Decision**: {entry['decision']}
- **Privacy Risk**: {entry['privacy_risk']}
- **Conditions Met**: {entry['conditions_met']}
- **Business Justification**: {entry['business_justification']}
"""
        
        return report
    
    def export_audit_trail(self, filepath: str):
        """Export audit trail to file"""
        audit_data = {
            "scenario_type": self.scenario_type,
            "export_timestamp": datetime.now().isoformat(),
            "policies": {k: {
                "data_type": v.data_type,
                "disclosure_level": v.disclosure_level.value,
                "privacy_risk": v.privacy_risk.name,
                "business_justification": v.business_justification,
                "conditions": v.conditions,
                "noise_parameters": v.noise_parameters
            } for k, v in self.policies.items()},
            "audit_trail": self.audit_trail
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(audit_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Audit trail exported to: {filepath}")

def create_disclosure_manager(scenario_type: str) -> MPCResultDisclosure:
    """Factory function: create disclosure manager"""
    return MPCResultDisclosure(scenario_type)

# Usage example
if __name__ == "__main__":
    # Create disclosure manager for financial scenarios
    financial_disclosure = create_disclosure_manager("financial")
    
    # Mock some computed results
    mock_results = {
        "mean_credit_score": 728.5,
        "credit_score_variance": 85.2,
        "income_debt_correlation": 0.65,
        "default_probability_mean": 0.23,
        "high_risk_customer_count": 45
    }
    
    context = {
        "sample_size": 150,
        "event_count": 45
    }
    
    # Batch evaluate disclosure
    disclosure_results = financial_disclosure.batch_evaluate_results(mock_results, context)
    
    print("Disclosed results:")
    for key, value in disclosure_results["disclosed_results"].items():
        print(f"  {key}: {value}")
    
    print(f"\nDisclosure summary: {disclosure_results['evaluation_summary']['total_disclosed']}/")
    print(f"{disclosure_results['evaluation_summary']['total_computed']} results were disclosed")