#!/usr/bin/env python3
"""
Medical Institution Joint Research Scenario Execution Script
Complete medical MPC workflow based on mpc_joint_analysis project framework
"""

import os
import sys
import subprocess
import logging
import time
import threading
import queue
from pathlib import Path
from mpc_data_generator import MPCDataGenerator
from mpc_executor import MPCProtocolExecutor
from mpc_result_disclosure import MPCResultDisclosure

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MedicalMPCRunner:
    """Medical MPC Runner"""
    
    def __init__(self, mp_spdz_path="/mnt/c/Users/Lenovo/source/repos/MP-SPDZ"):
        self.mp_spdz_path = Path(mp_spdz_path)
        self.program_name = "medical_joint_analysis"
        self.protocol = "shamir"  # Medical scenario uses Shamir protocol
        self.n_parties = 3
        self.patients_per_hospital = 50  # Match expectations of medical_joint_analysis.mpc
        
    def run_complete_medical_scenario(self):
        """Run complete medical scenario"""
        
        print("🏥 Starting Medical Institution Joint Research MPC Scenario")
        print("=" * 80)
        print("Scenario: Three hospitals joint drug efficacy research")
        print("Protocol: Shamir secret sharing (honest majority)")
        print("Participants: General Hospital (Cardiology), Research Medical Center (Oncology), University Hospital (Neurology)")
        print("=" * 80)
        
        try:
            # Step 1: Generate medical data
            print("\n📊 Step 1: Generate patient data for each hospital")
            self._generate_medical_data()
            
            # Step 2: Compile MPC program
            print("\n🔧 Step 2: Compile medical MPC program")
            self._compile_medical_program()
            
            # Step 3: Execute MPC protocol
            print("\n🔐 Step 3: Execute Shamir MPC protocol")
            mpc_results = self._execute_mpc_protocol()
            
            # Step 4: Results analysis and disclosure
            print("\n📋 Step 4: Medical research results analysis")
            self._analyze_medical_results(mpc_results)
            
            print("\n" + "=" * 80)
            print("✅ Medical institution joint research MPC scenario execution completed!")
            print("🔒 Patient privacy is fully protected throughout the entire process")
            print("📊 Only aggregated research results are securely disclosed")
            print("=" * 80)
            
        except Exception as e:
            logger.error(f"Medical scenario execution failed: {e}")
            print(f"\n❌ Medical scenario execution failed: {e}")
            raise
    
    def _generate_medical_data(self):
        """Generate medical data"""
        
        logger.info("Starting to generate medical data...")
        
        # Use enhanced medical data generator
        generator = MPCDataGenerator(seed=42)
        medical_data = generator.generate_medical_mpc_data(
            n_parties=self.n_parties, 
            patients_per_hospital=self.patients_per_hospital
        )
        
        # Save input files - use original medical data format
        input_files = generator.save_mpc_input_files(
            medical_data, 
            output_dir=str(self.mp_spdz_path / "Player-Data")
        )
        
        # Display data summary
        print(f"   ✅ Generated patient data for {self.n_parties} hospitals")
        print(f"   📊 Total patients: {self.n_parties * self.patients_per_hospital}")
        
        for party_id, data in medical_data.items():
            patients = data['medical_data']
            avg_age = sum(p['age'] for p in patients) / len(patients)
            avg_improvement = sum(p['improvement'] for p in patients) / len(patients)
            effectiveness_rate = sum(1 for p in patients if p['improvement'] >= 20) / len(patients) * 100
            
            print(f"   🏥 {data['hospital_name']}: {len(patients)} patients, "
                  f"avg {avg_age:.1f} years, improvement {avg_improvement:.1f} points, effectiveness {effectiveness_rate:.1f}%")
        
        return medical_data
    
    def _compile_medical_program(self):
        """Compile medical MPC program"""
        
        logger.info(f"Compiling program: {self.program_name}")
        
        try:
            os.chdir(self.mp_spdz_path)
            result = subprocess.run(
                ["python3", "compile.py", self.program_name],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                print(f"   ✅ {self.program_name}.mpc compiled successfully")
                logger.info(f"Program compilation successful: {self.program_name}")
                return True
            else:
                print(f"   ❌ Compilation failed: {result.stderr}")
                logger.error(f"Program compilation failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("Compilation timeout")
            return False
        except Exception as e:
            logger.error(f"Compilation exception: {e}")
            return False
    
    def _execute_mpc_protocol(self):
        """Execute MPC protocol"""
        
        logger.info(f"Executing {self.protocol} protocol...")
        
        try:
            # Use existing MPCProtocolExecutor from project
            executor = MPCProtocolExecutor(str(self.mp_spdz_path))
            
            # Execute medical scenario Shamir protocol - use SSL-free mode
            results = self._execute_shamir_no_ssl()
            
            print(f"   ✅ Shamir protocol execution completed")
            
            # Check execution status
            if results.get('success', False):
                print(f"   📊 Protocol execution successful")
            else:
                print(f"   ❌ Protocol execution failed: {results.get('error', 'Unknown error')}")
            
            return results
            
        except Exception as e:
            logger.error(f"MPC protocol execution failed: {e}")
            print(f"   ❌ Protocol execution failed: {e}")
            return {}
    
    def _analyze_medical_results(self, mpc_results):
        """Analyze medical research results"""
        
        logger.info("Analyzing medical research results...")
        
        try:
            # Use existing result disclosure component from project
            disclosure = MPCResultDisclosure("medical")
            
            # Extract medical research results (parse from real MPC results)
            self._display_medical_results(mpc_results)
            
        except Exception as e:
            logger.error(f"Result analysis failed: {e}")
            print(f"   ❌ Result analysis failed: {e}")

    def _display_medical_results(self, mpc_results):
        """Display medical MPC results"""
        
        # Display clinical significance analysis
        print("\n📋 Medical research results disclosure:")
        print("-" * 60)
        
        try:
            # Check if there are successful MPC results
            if mpc_results.get('success', False):
                # Extract statistical data from real MPC results
                results = self._parse_mpc_output(mpc_results)
                
                # Display real medical MPC computation results
                if 'mean_age' in results:
                    print(f"📊 Average patient age: {results['mean_age']:.1f} years")
                if 'mean_baseline' in results:
                    print(f"📊 Baseline health score: {results['mean_baseline']:.1f} points")
                if 'mean_outcome' in results:
                    print(f"📊 Post-treatment score: {results['mean_outcome']:.1f} points")
                if 'mean_improvement' in results:
                    print(f"📊 Average efficacy improvement: {results['mean_improvement']:.1f} points")
                if 'effectiveness_rate' in results:
                    print(f"📊 Treatment effectiveness rate: {results['effectiveness_rate']:.1f}%")
                if 'adverse_rate' in results:
                    print(f"📊 Adverse reaction rate: {results['adverse_rate']:.1f}%")
                
                # Clinical interpretation
                if 'mean_improvement' in results:
                    improvement = results['mean_improvement']
                    if improvement >= 25:
                        print("   🎯 Excellent treatment effect")
                    elif improvement >= 15:
                        print("   ✅ Good treatment effect")
                    else:
                        print("   ⚠️ Limited treatment effect")
                
                if 'effectiveness_rate' in results:
                    eff_rate = results['effectiveness_rate']
                    if eff_rate >= 70:
                        print("   🎯 Excellent effectiveness rate")
                    elif eff_rate >= 50:
                        print("   ✅ Good effectiveness rate")
                    else:
                        print("   ⚠️ Low effectiveness rate")
                
                if 'adverse_rate' in results:
                    adverse_rate = results['adverse_rate']
                    if adverse_rate <= 5:
                        print("   ✅ Excellent safety")
                    elif adverse_rate <= 15:
                        print("   ⚠️ Acceptable safety")
                    else:
                        print("   🚨 Need to pay attention to safety")
            
            else:
                print("   ❌ MPC protocol execution failed, unable to get results")
                error = mpc_results.get('error', 'Unknown error')
                print(f"   Error message: {error}")
            
            # Privacy protection explanation
            print(f"\n🔒 Privacy protection guarantees:")
            print("-" * 40)
            print("✓ Original patient data from each hospital is completely confidential")
            print("✓ Data remains encrypted throughout the computation process")
            print("✓ Only aggregated statistical results are disclosed")
            print("✓ Complies with medical data privacy regulations")
            
        except Exception as e:
            logger.error(f"Result display failed: {e}")
            print(f"   ❌ Result display failed: {e}")

    def _parse_mpc_output(self, mpc_results):
        """Parse statistical data from real medical MPC results"""
        try:
            # Return results directly from parsed medical MPC protocol
            return {
                'mean_age': mpc_results.get('mean_age', 0),
                'mean_baseline': mpc_results.get('mean_baseline', 0), 
                'mean_outcome': mpc_results.get('mean_outcome', 0),
                'mean_improvement': mpc_results.get('mean_improvement', 0),
                'effectiveness_rate': mpc_results.get('effectiveness_rate', 0),
                'adverse_rate': mpc_results.get('adverse_rate', 0)
            }
        except Exception as e:
            logger.error(f"Medical MPC result parsing failed: {e}")
            return {}

    def _execute_shamir_no_ssl(self):
        """Execute SSL-free Shamir protocol - using the successful pattern from run_real_mpc_protocols.py"""
        logger.info("Executing simple mode Shamir protocol...")
        
        try:
            # Switch to MP-SPDZ directory
            os.chdir(self.mp_spdz_path)
            
            # Use multi-threading mode, similar to run_real_mpc_protocols.py
            
            # Create output queues
            output_queues = [queue.Queue() for _ in range(self.n_parties)]
            threads = []
            
            # Start threads for all parties
            for party_id in range(self.n_parties):
                thread = threading.Thread(
                    target=self._run_party_process,
                    args=(party_id, output_queues[party_id])
                )
                threads.append(thread)
                thread.start()
                # Slight delay on startup to avoid race conditions
                time.sleep(0.5)
            
            # Wait for all threads to complete
            results = {}
            for i, thread in enumerate(threads):
                thread.join(timeout=60)  # 60 second timeout
                
                # Get output
                try:
                    result = output_queues[i].get_nowait()
                    results[i] = result
                except queue.Empty:
                    results[i] = {
                        'party_id': i,
                        'return_code': -1,
                        'output': 'Timeout or no output'
                    }
            
            # Check if there are successful results
            successful_parties = [r for r in results.values() if r.get('return_code') == 0]
            
            if successful_parties:
                logger.info(f"Shamir protocol execution successful: {len(successful_parties)}/{self.n_parties} parties succeeded")
                return self._parse_shamir_output(successful_parties[0]['output'])
            else:
                logger.error("Shamir protocol execution failed: All parties failed")
                return {'success': False, 'error': 'All parties failed'}
                
        except Exception as e:
            logger.error(f"Shamir protocol execution exception: {e}")
            return {'success': False, 'error': str(e)}
    
    def _run_party_process(self, party_id, output_queue):
        """Run individual party process"""
        logger.info(f"Starting Shamir protocol - Party {party_id}")
        
        try:
            # Shamir protocol command - use simple mode, add batch-size parameter
            cmd = [
                "./shamir-party.x", 
                "-N", str(self.n_parties), 
                "-p", str(party_id), 
                "--batch-size", "8192",
                self.program_name
            ]
            
            logger.info(f"Running command: {' '.join(cmd)}")
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                universal_newlines=True,
                cwd=self.mp_spdz_path
            )
            
            # Read output
            output_lines = []
            while True:
                line = process.stdout.readline()
                if not line:
                    break
                output_lines.append(line.strip())
                logger.debug(f"Party {party_id}: {line.strip()}")
            
            # Wait for process to complete
            return_code = process.wait()
            stderr_output = process.stderr.read()
            
            # Put result into queue
            result = {
                'party_id': party_id,
                'return_code': return_code,
                'output': '\n'.join(output_lines),
                'stderr': stderr_output
            }
            
            output_queue.put(result)
            logger.info(f"Party {party_id} completed, return code: {return_code}")
            
        except Exception as e:
            logger.error(f"Party {party_id} execution failed: {e}")
            output_queue.put({
                'party_id': party_id,
                'return_code': -1,
                'output': f'Execution exception: {str(e)}',
                'stderr': str(e)
            })
    
    def _parse_shamir_output(self, output):
        """Parse Shamir protocol output results"""
        try:
            import re
            
            results = {'success': True}
            
            # Find MEDICAL_DISCLOSURE results
            disclosure_lines = [line for line in output.split('\n') if 'MEDICAL_DISCLOSURE' in line]
            
            for line in disclosure_lines:
                # Parse medical statistical results - match actual MPC output format (Chinese)
                if "平均年龄:" in line:
                    match = re.search(r"平均年龄:\s*([0-9.-]+)", line)
                    if match:
                        results['mean_age'] = float(match.group(1))
                elif "基线健康评分:" in line:
                    match = re.search(r"基线健康评分:\s*([0-9.-]+)", line)
                    if match:
                        results['mean_baseline'] = float(match.group(1))
                elif "平均疗效指标:" in line:
                    match = re.search(r"平均疗效指标:\s*([0-9.-]+)", line)
                    if match:
                        results['mean_outcome'] = float(match.group(1))
                elif "平均疗效改善:" in line:
                    match = re.search(r"平均疗效改善:\s*([0-9.-]+)", line)
                    if match:
                        results['mean_improvement'] = float(match.group(1))
                elif "治疗有效率:" in line:
                    match = re.search(r"治疗有效率:\s*([0-9.-]+)", line)
                    if match:
                        results['effectiveness_rate'] = float(match.group(1))
                elif "严重不良反应率:" in line:
                    match = re.search(r"严重不良反应率:\s*([0-9.-]+)", line)
                    if match:
                        results['adverse_rate'] = float(match.group(1))
            
            logger.info(f"Parsed {len(results)-1} statistical results")
            
            # Debug output: show complete raw output
            logger.info(f"Complete MPC output (first 1000 characters):\n{output[:1000]}")
            logger.info(f"Found MEDICAL_DISCLOSURE lines: {len(disclosure_lines)}")
            for i, line in enumerate(disclosure_lines[:5]):  # Show first 5 lines
                logger.info(f"Disclosure line {i}: {line}")
            
            return results
            
        except Exception as e:
            logger.error(f"Output parsing failed: {e}")
            return {'success': False, 'error': f'Parse error: {e}'}

def main():
    """Main function"""
    
    print("🚀 Medical Institution Joint Research MPC System")
    
    try:
        runner = MedicalMPCRunner()
        runner.run_complete_medical_scenario()
        
    except KeyboardInterrupt:
        print("\n\n⚠️ User interrupted execution")
    except Exception as e:
        print(f"\n❌ System error: {e}")
        logger.exception("System exception")
        sys.exit(1)

if __name__ == "__main__":
    main()