#!/usr/bin/env python3
"""
Real MPC Data Generator
Generate private input data for each party for MP-SPDZ protocols
"""

import numpy as np
import pandas as pd
import os
from pathlib import Path
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)

class MPCDataGenerator:
    """MP-SPDZ Real Protocol Data Generator"""
    
    def __init__(self, seed: int = 42):
        self.seed = seed
        np.random.seed(seed)
    
    def generate_financial_mpc_data(self, n_parties: int = 3, customers_per_bank: int = 100) -> Dict[int, Dict]:
        """
        Generate real private input data for financial MPC
        Each bank only knows its own data, other data is kept confidential
        """
        party_data = {}
        
        # Bank configuration - More realistic risk distribution
        bank_configs = {
            0: {"name": "Bank Alpha", "risk_bias": 0.1, "avg_credit": 620, "credit_std": 95},   # High-risk bank, low credit score
            1: {"name": "Bank Beta", "risk_bias": 0.05, "avg_credit": 680, "credit_std": 85},   # Medium-risk bank
            2: {"name": "Bank Gamma", "risk_bias": -0.05, "avg_credit": 720, "credit_std": 70}  # Low-risk bank, high credit score
        }
        
        for party_id in range(n_parties):
            np.random.seed(self.seed + party_id * 1000)
            
            config = bank_configs[party_id]
            risk_bias = config["risk_bias"]
            avg_credit = config["avg_credit"]
            credit_std = config["credit_std"]
            
            # Generate customer data
            customers = []
            for i in range(customers_per_bank):
                # Create multi-tier credit score distribution
                if np.random.random() < 0.15:
                    # 15% high-risk customers: credit score 300-600
                    credit_score = np.random.uniform(300, 600)
                elif np.random.random() < 0.25:
                    # 25% medium-low risk customers: credit score 600-700
                    credit_score = np.random.uniform(600, 700)
                elif np.random.random() < 0.35:
                    # 35% medium-risk customers: credit score 700-750
                    credit_score = np.random.uniform(700, 750)
                else:
                    # 25% low-risk customers: credit score 750-850
                    credit_score = np.random.uniform(750, 850)
                
                # Add bank-specific bias
                credit_score = np.clip(credit_score + np.random.normal(0, credit_std * 0.2), 300, 850)
                
                # Correct income range: generate reasonable range of 30K-200K USD, adapted for sfix precision
                income_base = 50 + party_id * 20  # Bank differences: 50K, 70K, 90K base
                income = np.clip(np.random.normal(income_base, 25), 25, 150)  # 25K-150K range
                
                # Optimize debt ratio distribution, create more realistic risk stratification
                # Use bimodal distribution: 60% customers low risk, 40% customers medium-high risk
                if np.random.random() < 0.6:
                    # Low-risk customers: debt ratio 20%-45%
                    debt_ratio = np.random.beta(2, 4) * 0.45 + 0.20
                else:
                    # Medium-high risk customers: debt ratio 45%-80%
                    debt_ratio = np.random.beta(1.5, 2) * 0.35 + 0.45
                
                debt_ratio = min(0.8, max(0.15, debt_ratio))  # Ensure within reasonable range
                
                # Recalculate default risk - more realistic risk distribution
                credit_risk = (850 - credit_score) / 550  # 0-1 normalization
                income_risk = max(0, (60 - income) / 35)  # Lower income, higher risk
                debt_risk = debt_ratio  # Debt ratio directly as risk
                
                # Comprehensive risk score
                risk_score = (credit_risk * 0.4 + income_risk * 0.3 + debt_risk * 0.3) + risk_bias
                default_risk = max(0.05, min(0.95, risk_score))  # Wider risk range
                
                customer = {
                    'customer_id': f"BANK{party_id}_CUST_{i:05d}",
                    'credit_score': float(credit_score),
                    'income': float(income),
                    'debt_ratio': float(debt_ratio),
                    'default_risk': float(default_risk)
                }
                customers.append(customer)
            
            party_data[party_id] = {
                'bank_name': config["name"],
                'customer_count': customers_per_bank,
                'financial_data': customers  # Use 'financial_data' key for consistency
            }
            
            logger.info(f"Generated {customers_per_bank} customers for {config['name']}")
        
        return party_data
    
    def generate_medical_mpc_data(self, n_parties: int = 3, patients_per_hospital: int = 50) -> Dict[int, Dict]:
        """
        Generate enhanced private input data for medical MPC
        Support data format for medical_joint_analysis.mpc program
        Each hospital only knows its own patient data, other data is kept confidential
        """
        party_data = {}
        
        # Enhanced hospital configuration - Based on specialty characteristics
        hospital_configs = {
            0: {
                "name": "General Hospital (Cardiology)", 
                "specialization": "cardiology",
                "avg_age": 65, 
                "age_std": 12,
                "baseline_range": (40, 55),  # Cardiac patients have lower baseline
                "treatment_effectiveness": 0.65,
                "adverse_risk": 0.15
            },
            1: {
                "name": "Research Medical Center (Oncology)", 
                "specialization": "oncology",
                "avg_age": 58, 
                "age_std": 15,
                "baseline_range": (35, 50),  # Cancer patients have lowest baseline
                "treatment_effectiveness": 0.60,
                "adverse_risk": 0.25
            },
            2: {
                "name": "University Hospital (Neurology)", 
                "specialization": "neurology",
                "avg_age": 62, 
                "age_std": 18,
                "baseline_range": (45, 60),  # Neurology baseline is medium
                "treatment_effectiveness": 0.70,
                "adverse_risk": 0.10
            }
        }
        
        for party_id in range(n_parties):
            np.random.seed(self.seed + party_id * 2000)
            
            config = hospital_configs[party_id]
            
            # Generate patient data
            patients = []
            for i in range(patients_per_hospital):
                # 1. Patient age
                age = np.clip(np.random.normal(config["avg_age"], config["age_std"]), 18, 90)
                
                # 2. Baseline health score (0-100 points, considering age factors)
                baseline_min, baseline_max = config["baseline_range"]
                baseline_score = np.random.uniform(baseline_min, baseline_max)
                # Older age, slightly lower baseline score
                age_factor = max(0, (age - 40) * 0.15)
                baseline_score = max(0, baseline_score - age_factor)
                
                # 3. Primary efficacy indicator (based on baseline + treatment effect)
                treatment_improvement = np.random.normal(25, 12)  # Average improvement of 25 points
                if np.random.random() > config["treatment_effectiveness"]:
                    treatment_improvement *= 0.5  # Some patients have poor treatment response
                
                primary_outcome = min(100, max(0, baseline_score + treatment_improvement))
                
                # 4. Adverse event severity (0-10 points)
                if np.random.random() < config["adverse_risk"]:
                    adverse_event = np.random.exponential(3.0)  # Severity when adverse events occur
                else:
                    adverse_event = np.random.exponential(1.0)  # Mild or no adverse events
                
                adverse_event = min(10, max(0, adverse_event))
                
                # Create patient record
                patient = {
                    'patient_id': f"HOSP{party_id}_PAT_{i:05d}",
                    'age': int(age),
                    'baseline_score': int(baseline_score),
                    'primary_outcome': int(primary_outcome),
                    'adverse_event': int(adverse_event),
                    'improvement': int(primary_outcome - baseline_score)
                }
                patients.append(patient)
            
            party_data[party_id] = {
                'hospital_name': config["name"],
                'specialization': config["specialization"],
                'patient_count': patients_per_hospital,
                'medical_data': patients
            }
            
            # Calculate statistical information
            avg_age = np.mean([p['age'] for p in patients])
            avg_baseline = np.mean([p['baseline_score'] for p in patients])
            avg_outcome = np.mean([p['primary_outcome'] for p in patients])
            avg_improvement = np.mean([p['improvement'] for p in patients])
            effectiveness_rate = np.mean([p['improvement'] >= 20 for p in patients]) * 100
            avg_adverse = np.mean([p['adverse_event'] for p in patients])
            
            logger.info(f"Generated {patients_per_hospital} patients for {config['name']}")
            logger.info(f"  Average age: {avg_age:.1f} years, Baseline: {avg_baseline:.1f} points")
            logger.info(f"  Efficacy: {avg_outcome:.1f} points, Improvement: {avg_improvement:.1f} points")
            logger.info(f"  Effectiveness rate: {effectiveness_rate:.1f}%, Adverse events: {avg_adverse:.1f} points")
        
        return party_data
    
    def save_mpc_input_files(self, party_data: Dict[int, Dict], output_dir: str = "Player-Data"):
        """
        Save party data in MP-SPDZ input file format
        Each party can only access their own input file
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        saved_files = {}
        
        for party_id, data in party_data.items():
            # Create input file for this party
            input_file = output_path / f"Input-P{party_id}-0"
            
            with open(input_file, 'w') as f:
                if 'financial_data' in data:
                    # Financial data format
                    f.write(f"{data['customer_count']}\n")
                    for customer in data['financial_data']:
                        f.write(f"{customer['credit_score']:.2f}\n")
                        f.write(f"{customer['income']:.2f}\n") 
                        f.write(f"{customer['debt_ratio']:.6f}\n")
                elif 'medical_data' in data:
                    # Enhanced medical data format - Match medical_joint_analysis.mpc program
                    for patient in data['medical_data']:
                        # Write in the reading order of medical_joint_analysis.mpc
                        f.write(f"{patient['age']}\n")              # Patient age
                        f.write(f"{patient['baseline_score']}\n")   # Baseline health score
                        f.write(f"{patient['primary_outcome']}\n")  # Primary efficacy indicator
                        f.write(f"{patient['adverse_event']}\n")    # Adverse event severity
            
            saved_files[party_id] = str(input_file)
            logger.info(f"Saved Party {party_id} input to {input_file}")
        
        return saved_files
    
    def create_mpc_network_config(self, n_parties: int = 3, base_port: int = 5000):
        """Create MP-SPDZ network configuration file"""
        
        # Create hosts file
        hosts_content = []
        for i in range(n_parties):
            hosts_content.append(f"localhost:{base_port + i}\n")
        
        with open("hosts", 'w') as f:
            f.writelines(hosts_content)
        
        logger.info(f"Created network config for {n_parties} parties on ports {base_port}-{base_port + n_parties - 1}")
        
        return "hosts"

def generate_certificates_for_mpc(n_parties: int = 3):
    """Generate SSL certificates for MPC parties (if needed)"""
    
    cert_dir = Path("certs_financial")
    cert_dir.mkdir(exist_ok=True)
    
    # Simplified version: create certificate placeholder files
    for party_id in range(n_parties):
        cert_file = cert_dir / f"party_{party_id}.pem"
        key_file = cert_dir / f"party_{party_id}.key"
        
        # In a real environment, real SSL certificates should be generated here
        with open(cert_file, 'w') as f:
            f.write(f"# Certificate for Party {party_id}\n")
        with open(key_file, 'w') as f:
            f.write(f"# Private key for Party {party_id}\n")
    
    logger.info(f"Generated certificate files for {n_parties} parties")
    return str(cert_dir)

def main_medical_scenario():
    """Medical scenario main function"""
    print("🏥 Generating Medical Institution Joint Research MPC Data...")
    print("=" * 60)
    
    # Generate MPC data
    generator = MPCDataGenerator()
    
    # Generate medical data
    medical_data = generator.generate_medical_mpc_data(n_parties=3, patients_per_hospital=50)
    
    # Save input files
    input_files = generator.save_mpc_input_files(medical_data, output_dir="../Player-Data")
    
    # Create network configuration
    network_config = generator.create_mpc_network_config()
    
    print("\n📋 Medical MPC Data Generation Summary:")
    print("-" * 40)
    print(f"Participating hospitals: {len(medical_data)}")
    print(f"Total patients: {sum(data['patient_count'] for data in medical_data.values())}")
    
    # Display detailed information for each hospital
    for party_id, data in medical_data.items():
        patients = data['medical_data']
        avg_age = np.mean([p['age'] for p in patients])
        avg_improvement = np.mean([p['improvement'] for p in patients])
        effectiveness_rate = np.mean([p['improvement'] >= 20 for p in patients]) * 100
        
        print(f"\n{data['hospital_name']}:")
        print(f"  Specialty: {data['specialization']}")
        print(f"  Patient count: {data['patient_count']}")
        print(f"  Average age: {avg_age:.1f} years")
        print(f"  Average improvement: {avg_improvement:.1f} points")
        print(f"  Treatment effectiveness rate: {effectiveness_rate:.1f}%")
    
    print(f"\nInput files: {list(input_files.values())}")
    print(f"Network configuration: {network_config}")
    
    print("\n✅ Medical MPC data preparation completed!")
    print("📋 You can run the following commands to execute MPC protocol:")
    print("   python3 compile.py medical_joint_analysis")
    print("   ./shamir-party.x -N 3 -p <party_id> medical_joint_analysis")

def main_financial_scenario():
    """Financial scenario main function - Keep original logic unchanged"""
    print("🏦 Generating Financial MPC Data...")
    
    # Generate MPC data
    generator = MPCDataGenerator()
    
    financial_data = generator.generate_financial_mpc_data(n_parties=3, customers_per_bank=100)
    
    # Save input files
    input_files = generator.save_mpc_input_files(financial_data)
    
    # Create network configuration
    network_config = generator.create_mpc_network_config()
    
    # Generate certificates
    cert_dir = generate_certificates_for_mpc()
    
    print("\n📋 MPC Data Generation Summary:")
    print(f"Parties: {len(financial_data)}")
    print(f"Total customers: {sum(data['customer_count'] for data in financial_data.values())}")
    print(f"Input files: {list(input_files.values())}")
    print(f"Network config: {network_config}")
    print(f"Certificates: {cert_dir}/")
    print("\n✅ Ready for MP-SPDZ protocol execution!")

if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO, 
                       format='%(asctime)s - %(levelname)s - %(message)s')
    
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "medical":
        main_medical_scenario()
    elif len(sys.argv) > 1 and sys.argv[1] == "financial":
        main_financial_scenario()
    else:
        # Default behavior unchanged - run financial scenario
        main_financial_scenario()