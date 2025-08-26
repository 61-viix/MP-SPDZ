#!/usr/bin/env python3
"""
Real MP-SPDZ Protocol Executor
Execute real multi-party secure computation protocols
"""

import subprocess
import threading
import time
import os
import signal
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import re

logger = logging.getLogger(__name__)

class MPCProtocolExecutor:
    """MP-SPDZ Protocol Executor"""
    
    def __init__(self, mp_spdz_path: str = "/mnt/c/Users/Lenovo/source/repos/MP-SPDZ"):
        self.mp_spdz_path = Path(mp_spdz_path)
        self.processes = []
        self.results = {}
        
    def setup_mascot_protocol(self, n_parties: int = 3, program: str = "financial_risk_analysis"):
        """Setup MASCOT protocol environment"""
        
        # Switch to MP-SPDZ directory
        os.chdir(self.mp_spdz_path)
        
        # Check if program is compiled
        bytecode_file = self.mp_spdz_path / "Programs" / "Bytecode" / f"{program}-0.bc"
        if not bytecode_file.exists():
            raise FileNotFoundError(f"Program {program} not compiled. Run: python3 compile.py {program}")
        
        logger.info(f"Setting up MASCOT protocol for {n_parties} parties")
        logger.info(f"Program: {program}")
        logger.info(f"Bytecode: {bytecode_file}")
        
        return True
    
    def run_mascot_offline_phase(self, n_parties: int = 3, program: str = "financial_risk_analysis"):
        """Run MASCOT protocol preprocessing phase (offline phase) - all parties run simultaneously"""
        
        logger.info("Starting MASCOT offline phase for all parties...")
        
        try:
            # Start offline process for each party
            processes = []
            
            for party_id in range(n_parties):
                cmd = [
                    "./mascot-offline.x",
                    "-N", str(n_parties),
                    "-p", str(party_id),
                    program
                ]
                
                logger.info(f"Starting offline Party {party_id}: {' '.join(cmd)}")
                
                # Start process
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    cwd=self.mp_spdz_path,
                    text=True
                )
                processes.append((party_id, process))
            
            # Wait for all processes to complete
            all_success = True
            for party_id, process in processes:
                try:
                    stdout, stderr = process.communicate(timeout=120)
                    returncode = process.returncode
                    
                    if returncode == 0:
                        logger.info(f"Offline Party {party_id} completed successfully")
                    else:
                        logger.error(f"Offline Party {party_id} failed with code {returncode}")
                        logger.error(f"Stderr: {stderr}")
                        all_success = False
                        
                except subprocess.TimeoutExpired:
                    logger.error(f"Offline Party {party_id} timed out")
                    process.kill()
                    all_success = False
            
            if all_success:
                logger.info("MASCOT offline phase completed successfully for all parties")
                return True
            else:
                logger.error("MASCOT offline phase failed for one or more parties")
                return False
                
        except Exception as e:
            logger.error(f"MASCOT offline phase failed: {e}")
            return False
    
    def run_mascot_online_phase(self, n_parties: int = 3, program: str = "financial_risk_analysis") -> Dict:
        """Run MASCOT protocol online phase (actual MPC computation)"""
        
        logger.info("Starting MASCOT online phase...")
        
        # Start process for each party
        processes = []
        output_files = []
        
        for party_id in range(n_parties):
            # Output file for each party
            output_file = f"party{party_id}_output.txt"
            output_files.append(output_file)
            
            # MASCOT online phase command - fix parameter format
            cmd = [
                "./mascot-party.x",
                "-N", str(n_parties),
                "-p", str(party_id),
                program
            ]
            
            logger.info(f"Starting Party {party_id}: {' '.join(cmd)}")
            
            # Start party process - write both stdout and stderr to output file
            with open(output_file, 'w') as f:
                process = subprocess.Popen(
                    cmd,
                    stdout=f,
                    stderr=subprocess.STDOUT,  # Redirect stderr to stdout
                    cwd=self.mp_spdz_path,
                    text=True
                )
                processes.append((party_id, process, output_file))
        
        # Wait for all processes to complete
        results = {}
        for party_id, process, output_file in processes:
            try:
                # Wait up to 60 seconds
                stdout, stderr = process.communicate(timeout=60)
                returncode = process.returncode
                
                # Read output
                with open(output_file, 'r') as f:
                    output = f.read()
                
                results[party_id] = {
                    'returncode': returncode,
                    'output': output,
                    'stderr': stderr,
                    'success': returncode == 0
                }
                
                logger.info(f"Party {party_id} finished with return code {returncode}")
                
            except subprocess.TimeoutExpired:
                logger.warning(f"Party {party_id} timed out")
                process.kill()
                results[party_id] = {
                    'returncode': -1,
                    'output': "Process timed out",
                    'stderr': "Timeout",
                    'success': False
                }
        
        return results
    
    def parse_mpc_results(self, results: Dict) -> Dict:
        """Parse MPC computation results"""
        
        logger.info("Parsing MPC computation results...")
        
        # Find results from successfully completed parties
        successful_results = [r for r in results.values() if r['success']]
        
        if not successful_results:
            logger.error("No successful MPC results found")
            return {
                'protocol_execution': 'FAILED',
                'success': False,
                'error': 'All MASCOT parties failed to execute',
                'note': 'Real MASCOT protocol execution failed - no simulated data used'
            }
        
        # Get results from the first successful party
        primary_result = successful_results[0]
        output_text = primary_result['output']
        
        # Print full output for debugging
        logger.info(f"Full MPC output text:\n{output_text}")
        
        # Parse statistical results
        parsed_results = {}
        
        try:
            # Parse results marked with BUSINESS_DISCLOSURE
            disclosure_lines = [line for line in output_text.split('\n') if 'BUSINESS_DISCLOSURE' in line and ':' in line]
            logger.info(f"Found {len(disclosure_lines)} business disclosure lines")
            
            for line in disclosure_lines:
                logger.info(f"Processing disclosure line: {line}")
                
                # 解析新的格式：BUSINESS_DISCLOSURE - Mean X (Credit Score): 725.3
                if "Mean X (Credit Score):" in line:
                    credit_match = re.search(r"Mean X \(Credit Score\):\s*([\d.-]+)", line)
                    if credit_match:
                        parsed_results['mean_credit_score'] = float(credit_match.group(1))
                
                elif "Mean Y (Income" in line:
                    income_match = re.search(r"Mean Y \(Income.*?\):\s*([\d.-]+)", line)
                    if income_match:
                        parsed_results['mean_income'] = float(income_match.group(1))
                
                elif "Variance X:" in line:
                    var_x_match = re.search(r"Variance X:\s*([\d.-]+)", line)
                    if var_x_match:
                        parsed_results['variance_credit_score'] = float(var_x_match.group(1))
                
                elif "Variance Y" in line:
                    var_y_match = re.search(r"Variance Y.*?:\s*([\d.-]+)", line)
                    if var_y_match:
                        parsed_results['variance_income'] = float(var_y_match.group(1))
                
                elif "Covariance X-Y" in line:
                    cov_match = re.search(r"Covariance X-Y.*?:\s*([\d.-]+)", line)
                    if cov_match:
                        parsed_results['covariance_credit_income'] = float(cov_match.group(1))
            
            # Chinese parsing as backup
            if not parsed_results:
                # Parse Chinese output
                if "总客户数:" in output_text:
                    total_customers = re.search(r"总客户数:\s*(\d+)", output_text)
                    if total_customers:
                        parsed_results['total_customers'] = int(total_customers.group(1))
                
                if "平均信用评分:" in output_text:
                    avg_credit = re.search(r"平均信用评分:\s*([\d.-]+)", output_text)
                    if avg_credit:
                        parsed_results['mean_credit_score'] = float(avg_credit.group(1))
            
            logger.info(f"Successfully parsed MPC results: {parsed_results}")
            
        except Exception as e:
            logger.error(f"Error parsing results: {e}")
            return {
                'protocol_execution': 'PARSING_FAILED',
                'success': False,
                'error': f'Failed to parse MASCOT output: {str(e)}',
                'note': 'Protocol execution successful but result parsing failed - no simulated data used'
            }
        
        # If parsing failed, report parsing issue
        if not parsed_results:
            logger.warning("Could not parse MPC results")
            return {
                'protocol_execution': 'PARSING_FAILED',
                'success': False,
                'error': 'No parseable results found in MASCOT output',
                'note': 'Protocol execution successful but unable to parse results - no simulated data used'
            }
        
        # Parsing successful, add protocol execution status
        final_results = {
            'protocol_execution': 'SUCCESSFUL',
            'success': True,
            'protocol': 'MASCOT',
            'n_parties': len(successful_results),
            'program': 'joint_statistics',
            'offline_phase': 'successful',
            'online_phase_success': True
        }
        
        # Merge parsed statistical results
        final_results.update(parsed_results)
        
        return final_results
    
# Removed generate_fallback_results function - no longer providing simulated data
    
    def execute_financial_mpc(self, n_parties: int = 3, program: str = "financial_risk_analysis") -> Dict:
        """Execute complete financial MPC computation workflow"""
        
        logger.info("=== Starting Financial MPC Execution ===")
        
        try:
            # 1. Setup protocol environment
            self.setup_mascot_protocol(n_parties, program)
            
            # 2. Run offline phase
            offline_success = self.run_mascot_offline_phase(n_parties, program)
            if not offline_success:
                logger.error("MASCOT offline phase failed, cannot proceed to online phase")
                return {
                    'protocol_execution': 'FAILED',
                    'protocol': 'MASCOT',
                    'n_parties': n_parties,
                    'program': program,
                    'success': False,
                    'error': 'MASCOT offline phase failed',
                    'note': 'MASCOT protocol preprocessing phase failed - no simulated data used'
                }
            
            # 3. Run online phase
            online_results = self.run_mascot_online_phase(n_parties, program)
            
            # 4. Parse results
            parsed_results = self.parse_mpc_results(online_results)
            
            # 5. Add metadata
            parsed_results.update({
                'protocol': 'MASCOT',
                'n_parties': n_parties,
                'program': program,
                'offline_phase': offline_success,
                'online_phase_success': any(r['success'] for r in online_results.values())
            })
            
            logger.info("=== Financial MPC Execution Completed ===")
            return parsed_results
            
        except Exception as e:
            logger.error(f"MPC execution failed: {e}")
            # Don't return simulated data, directly report protocol execution failure
            return {
                'protocol_execution': 'FAILED',
                'protocol': 'MASCOT',
                'n_parties': n_parties,
                'program': program,
                'success': False,
                'error': f'MASCOT protocol execution failed: {str(e)}',
                'note': 'Real MASCOT protocol execution failed - no simulated data used'
            }
    
    def run_shamir_protocol(self, n_parties: int = 3, program: str = "joint_statistics") -> Dict:
        """Run real Shamir protocol (non-emulation) - resolve SSL handshake conflicts"""
        
        logger.info(f"Starting REAL Shamir protocol for {program}...")
        
        # Check if shamir-party.x exists
        shamir_executable = "./shamir-party.x"
        shamir_full_path = self.mp_spdz_path / "shamir-party.x"
        if not shamir_full_path.exists():
            logger.error(f"Shamir executable not found: {shamir_full_path}")
            return {'protocol_execution': 'FAILED', 'error': 'Shamir executable not found', 'success': False}
        
        # Switch to MP-SPDZ directory
        os.chdir(self.mp_spdz_path)
        
        # Method 1: Try using Server.x coordinator startup
        logger.info("Attempting Shamir protocol with Server.x coordinator...")
        results = self._run_shamir_with_coordinator(n_parties, program)
        
        # Check if there are successful results
        if any(r.get('success', False) for r in results.values()):
            logger.info("Shamir protocol with coordinator succeeded!")
            return results
        
        # Method 2: If coordinator fails, try sequential startup
        logger.info("Coordinator failed, trying sequential startup with port separation...")
        results = self._run_shamir_sequential(n_parties, program)
        
        return results
    
    def _run_shamir_with_coordinator(self, n_parties: int, program: str) -> Dict:
        """Run Shamir protocol using Server.x coordinator"""
        
        # Start Server.x coordinator
        server_process = None
        try:
            server_cmd = ["./Server.x", str(n_parties), "5000"]
            logger.info(f"Starting Server.x coordinator: {' '.join(server_cmd)}")
            
            server_process = subprocess.Popen(
                server_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=self.mp_spdz_path,
                text=True
            )
            
            # Wait for server startup
            time.sleep(3)
            
            # Check if server is still running
            if server_process.poll() is not None:
                logger.warning("Server.x coordinator exited early")
                return self._run_shamir_direct(n_parties, program)
            
            # Start each party
            processes = []
            
            for party_id in range(n_parties):
                output_file = self.mp_spdz_path / f"shamir_party{party_id}_output.txt"
                
                cmd = [
                    "./shamir-party.x",
                    "-h", "localhost",
                    "-p", str(party_id),
                    "-N", str(n_parties),
                    program
                ]
                
                logger.info(f"Starting Shamir Party {party_id} with coordinator")
                
                with open(output_file, 'w') as f:
                    process = subprocess.Popen(
                        cmd,
                        stdout=f,
                        stderr=subprocess.STDOUT,
                        cwd=self.mp_spdz_path,
                        text=True
                    )
                    processes.append((party_id, process, output_file))
                
                # Sequential startup to reduce conflicts
                time.sleep(2)
            
            # Wait for all processes to complete
            results = {}
            for party_id, process, output_file in processes:
                try:
                    returncode = process.wait(timeout=90)
                    
                    with open(output_file, 'r') as f:
                        output = f.read()
                    
                    results[party_id] = {
                        'returncode': returncode,
                        'output': output,
                        'stderr': '',
                        'success': returncode == 0
                    }
                    
                    logger.info(f"Coordinated Shamir Party {party_id} finished with code {returncode}")
                    if returncode == 0:
                        logger.info(f"Party {party_id} SUCCESS - output length: {len(output)}")
                    else:
                        logger.warning(f"Party {party_id} FAILED - first 200 chars: {output[:200]}")
                    
                except subprocess.TimeoutExpired:
                    logger.warning(f"Shamir Party {party_id} timed out")
                    process.kill()
                    process.wait()
                    results[party_id] = {
                        'returncode': -1,
                        'output': f"Party {party_id} timed out during execution",
                        'stderr': "Timeout",
                        'success': False
                    }
            
            return results
            
        except Exception as e:
            logger.error(f"Coordinator execution failed: {e}")
            return {i: {'returncode': -1, 'output': f"Coordinator error: {e}", 'success': False} for i in range(n_parties)}
        finally:
            # Cleanup Server.x process
            if server_process and server_process.poll() is None:
                try:
                    server_process.terminate()
                    server_process.wait(timeout=5)
                except:
                    server_process.kill()
    
    def _run_shamir_sequential(self, n_parties: int, program: str) -> Dict:
        """Sequential startup of Shamir protocol, using port separation to avoid conflicts"""
        
        processes = []
        results = {}
        
        # Clean up previous output files
        for party_id in range(n_parties):
            output_file = self.mp_spdz_path / f"shamir_party{party_id}_output.txt"
            if output_file.exists():
                output_file.unlink()
        
        # Start in order, using different port bases
        for party_id in range(n_parties):
            output_file = self.mp_spdz_path / f"shamir_party{party_id}_output.txt"
            port_base = 5000 + party_id * 100  # Allocate sufficient port space for each party
            
            cmd = [
                "./shamir-party.x",
                "-N", str(n_parties),
                "-p", str(party_id),
                "-pn", str(port_base),  # Use different port bases
                program
            ]
            
            logger.info(f"Starting sequential Shamir Party {party_id} on port base {port_base}")
            
            try:
                with open(output_file, 'w') as f:
                    process = subprocess.Popen(
                        cmd,
                        stdout=f,
                        stderr=subprocess.STDOUT,
                        cwd=self.mp_spdz_path,
                        text=True
                    )
                    processes.append((party_id, process, output_file))
                
                # Longer startup interval to ensure previous process fully starts
                time.sleep(5)
                
            except Exception as e:
                logger.error(f"Failed to start sequential party {party_id}: {e}")
                results[party_id] = {
                    'returncode': -1,
                    'output': f"Failed to start party {party_id}: {e}",
                    'stderr': str(e),
                    'success': False
                }
        
        # Wait for all processes to complete
        for party_id, process, output_file in processes:
            try:
                returncode = process.wait(timeout=120)  # Longer timeout
                
                with open(output_file, 'r') as f:
                    output = f.read()
                
                results[party_id] = {
                    'returncode': returncode,
                    'output': output,
                    'stderr': '',
                    'success': returncode == 0
                }
                
                logger.info(f"Sequential Shamir Party {party_id} finished with code {returncode}")
                if returncode == 0:
                    logger.info(f"Party {party_id} SUCCESS - output length: {len(output)}")
                else:
                    logger.warning(f"Party {party_id} FAILED - error preview: {output[:300]}")
                
            except subprocess.TimeoutExpired:
                logger.warning(f"Sequential Shamir Party {party_id} timed out")
                process.kill()
                process.wait()
                results[party_id] = {
                    'returncode': -1,
                    'output': f"Party {party_id} timed out during sequential execution",
                    'stderr': "Timeout",
                    'success': False
                }
        
        return results
    
    def _run_shamir_direct(self, n_parties: int, program: str) -> Dict:
        """Direct startup of Shamir protocol (no coordinator)"""
        
        processes = []
        results = {}
        
        for party_id in range(n_parties):
            output_file = self.mp_spdz_path / f"shamir_party{party_id}_output.txt"
            
            cmd = [
                "./shamir-party.x",
                "-N", str(n_parties),
                "-p", str(party_id),
                program
            ]
            
            logger.info(f"Starting direct Shamir Party {party_id}")
            
            with open(output_file, 'w') as f:
                process = subprocess.Popen(
                    cmd,
                    stdout=f,
                    stderr=subprocess.STDOUT,
                    cwd=self.mp_spdz_path,
                    text=True
                )
                processes.append((party_id, process, output_file))
            
            time.sleep(1)  # Short interval
        
        # Wait for processes to complete
        for party_id, process, output_file in processes:
            try:
                returncode = process.wait(timeout=60)
                
                with open(output_file, 'r') as f:
                    output = f.read()
                
                results[party_id] = {
                    'returncode': returncode,
                    'output': output,
                    'stderr': '',
                    'success': returncode == 0
                }
                
                logger.info(f"Direct Shamir Party {party_id} finished with code {returncode}")
                
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                results[party_id] = {
                    'returncode': -1,
                    'output': f"Party {party_id} timed out in direct mode",
                    'stderr': "Timeout",
                    'success': False
                }
        
        return results
    
    def parse_shamir_results(self, results: Dict) -> Dict:
        """Parse Shamir protocol MPC computation results - no simulated data fallback"""
        
        logger.info("Parsing Shamir MPC computation results...")
        
        # Find results from successfully completed parties
        successful_results = [r for r in results.values() if r.get('success', False)]
        
        if not successful_results:
            logger.error("No successful Shamir MPC results found")
            # Analyze failure reasons
            failure_reasons = []
            for party_id, result in results.items():
                if not result.get('success', False):
                    output = result.get('output', '')
                    if 'SSL error' in output:
                        failure_reasons.append(f"Party {party_id}: SSL handshake failed")
                    elif 'timeout' in output.lower():
                        failure_reasons.append(f"Party {party_id}: Execution timeout")
                    elif result.get('returncode', 0) != 0:
                        failure_reasons.append(f"Party {party_id}: Process failed (code {result.get('returncode')})")
                    else:
                        failure_reasons.append(f"Party {party_id}: Unknown failure")
            
            return {
                'protocol_execution': 'FAILED', 
                'success': False,
                'error': 'Real Shamir protocol execution failed',
                'failure_details': failure_reasons,
                'note': 'Real MPC protocol execution failed - no simulated data used'
            }
        
        # Get results from successful parties
        primary_result = successful_results[0]
        output_text = primary_result.get('output', '')
        
        # Print full output for debugging
        logger.info(f"Full Shamir MPC output text (length: {len(output_text)}):\n{output_text[:1000]}...")
        
        # Parse statistical results
        parsed_results = {'protocol_execution': 'SUCCESS', 'success': True}
        
        try:
            # Parse results marked with BUSINESS_DISCLOSURE
            disclosure_lines = [line for line in output_text.split('\n') if 'BUSINESS_DISCLOSURE' in line]
            logger.info(f"Found {len(disclosure_lines)} business disclosure lines")
            
            if disclosure_lines:
                logger.info("Processing reveal mechanism outputs...")
                for line in disclosure_lines:
                    logger.info(f"Processing disclosure line: {line}")
                    
                    # Parse different types of disclosures
                    if "Mean X:" in line:
                        mean_x_match = re.search(r"Mean X:\s*([0-9.-]+)", line)
                        if mean_x_match:
                            parsed_results['mean_x'] = float(mean_x_match.group(1))
                    
                    elif "Mean Y:" in line:
                        mean_y_match = re.search(r"Mean Y:\s*([0-9.-]+)", line)
                        if mean_y_match:
                            parsed_results['mean_y'] = float(mean_y_match.group(1))
                    
                    elif "Variance X:" in line:
                        var_x_match = re.search(r"Variance X:\s*([0-9.-]+)", line)
                        if var_x_match:
                            parsed_results['variance_x'] = float(var_x_match.group(1))
                    
                    elif "Variance Y:" in line:
                        var_y_match = re.search(r"Variance Y:\s*([0-9.-]+)", line)
                        if var_y_match:
                            parsed_results['variance_y'] = float(var_y_match.group(1))
                    
                    elif "Correlation X-Y:" in line:
                        corr_match = re.search(r"Correlation X-Y:\s*([0-9.-]+)", line)
                        if corr_match:
                            parsed_results['correlation_xy'] = float(corr_match.group(1))
                    
                    elif "Beta Coefficient:" in line:
                        beta_match = re.search(r"Beta Coefficient:\s*([0-9.-]+)", line)
                        if beta_match:
                            parsed_results['beta_coefficient'] = float(beta_match.group(1))
                
                logger.info(f"Successfully parsed {len(parsed_results)-2} real MPC results from reveal mechanism")
            else:
                logger.warning("No BUSINESS_DISCLOSURE lines found in output, but protocol succeeded")
                parsed_results['note'] = 'Protocol executed successfully but no reveal outputs found'
            
        except Exception as e:
            logger.error(f"Error parsing Shamir results: {e}")
            return {
                'protocol_execution': 'PARSING_FAILED',
                'success': False,
                'error': f'Failed to parse protocol output: {e}',
                'raw_output_length': len(output_text),
                'note': 'Real protocol execution successful but result parsing failed'
            }
        
        return parsed_results
    
# Removed generate_medical_fallback_results function - no longer providing simulated data
    
    def execute_medical_mpc(self, n_parties: int = 3, program: str = "joint_statistics") -> Dict:
        """Execute complete medical MPC computation workflow (using Shamir protocol) - no simulated data fallback"""
        
        logger.info("=== Starting Medical MPC Execution (Shamir Protocol) ===")
        
        try:
            # 1. Check if program is compiled
            bytecode_file = self.mp_spdz_path / "Programs" / "Bytecode" / f"{program}-0.bc"
            if not bytecode_file.exists():
                error_msg = f"Program {program} not compiled. Run: python3 compile.py {program}"
                logger.error(error_msg)
                return {
                    'protocol_execution': 'FAILED',
                    'protocol': 'Shamir',
                    'n_parties': n_parties,
                    'program': program,
                    'error': error_msg,
                    'success': False,
                    'note': 'MPC program compilation check failed'
                }
            
            # 2. Run Shamir protocol
            logger.info(f"Executing real Shamir protocol for {program}...")
            shamir_results = self.run_shamir_protocol(n_parties, program)
            
            # 3. Check protocol execution status
            execution_success = any(r.get('success', False) for r in shamir_results.values() if isinstance(r, dict))
            
            if not execution_success:
                # Protocol execution failed, analyze reasons
                logger.error("Shamir protocol execution failed for all parties")
                failure_analysis = {
                    'protocol_execution': 'FAILED',
                    'protocol': 'Shamir',
                    'n_parties': n_parties,
                    'program': program,
                    'success': False,
                    'error': 'All parties failed to execute Shamir protocol',
                    'party_results': shamir_results,
                    'note': 'Real Shamir protocol execution failed - no simulated data used'
                }
                
                # Add detailed failure analysis
                failure_details = []
                for party_id, result in shamir_results.items():
                    if isinstance(result, dict):
                        output = result.get('output', '')
                        if 'SSL' in output:
                            failure_details.append(f"Party {party_id}: SSL handshake failed")
                        elif 'timeout' in output.lower():
                            failure_details.append(f"Party {party_id}: Execution timeout")
                        else:
                            failure_details.append(f"Party {party_id}: Process failed (code {result.get('returncode', 'unknown')})")
                
                failure_analysis['failure_details'] = failure_details
                logger.info("=== Medical MPC Execution Failed ===")
                return failure_analysis
            
            # 4. Parse results
            logger.info("Protocol executed successfully, parsing results...")
            parsed_results = self.parse_shamir_results(shamir_results)
            
            # 5. Add metadata
            parsed_results.update({
                'protocol': 'Shamir',
                'n_parties': n_parties,
                'program': program,
                'execution_success': True
            })
            
            logger.info("=== Medical MPC Execution Completed Successfully ===")
            return parsed_results
            
        except Exception as e:
            logger.error(f"Medical MPC execution failed with exception: {e}")
            return {
                'protocol_execution': 'EXCEPTION',
                'protocol': 'Shamir',
                'n_parties': n_parties,
                'program': program,
                'error': str(e),
                'success': False,
                'note': 'Medical MPC execution encountered exception - no simulated data used'
            }

    def cleanup(self):
        """Clean up resources"""
        
        # Terminate all processes
        for process in self.processes:
            try:
                if process.poll() is None:
                    process.terminate()
                    process.wait(timeout=5)
            except:
                try:
                    process.kill()
                except:
                    pass
        
        self.processes.clear()
        logger.info("Cleaned up MPC processes")

if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO, 
                       format='%(asctime)s - %(levelname)s - %(message)s')
    
    # Execute MPC
    executor = MPCProtocolExecutor()
    
    try:
        results = executor.execute_financial_mpc()
        print("\n🔐 MPC Execution Results:")
        for key, value in results.items():
            print(f"  {key}: {value}")
    
    finally:
        executor.cleanup()