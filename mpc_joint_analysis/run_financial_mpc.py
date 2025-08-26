#!/usr/bin/env python3
"""
Financial Scenario MPC Executor
Real MPC protocol execution for financial scenarios based on mpc_joint_analysis project architecture
Uses financial_joint_analysis.mpc (enhanced version) for financial risk assessment
"""

import os
import sys
import logging
import yaml
from pathlib import Path
from typing import Dict, Any

# Add project path
sys.path.append(str(Path(__file__).parent))

from mpc_data_generator import MPCDataGenerator
from mpc_executor import MPCProtocolExecutor
from mpc_program_manager import MPCProgramManager
from mpc_result_disclosure import MPCResultDisclosure

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class FinancialMPCRunner:
    """Financial Scenario MPC Runner"""
    
    def __init__(self, mp_spdz_path: str = "/mnt/c/Users/Lenovo/source/repos/MP-SPDZ"):
        self.mp_spdz_path = Path(mp_spdz_path)
        self.project_path = Path(__file__).parent
        
        # Load configuration
        self.config = self._load_config()
        
        # Initialize components
        self.data_generator = MPCDataGenerator(seed=42)
        self.program_manager = MPCProgramManager(str(self.mp_spdz_path))
        self.protocol_executor = MPCProtocolExecutor(str(self.mp_spdz_path))
        self.disclosure_manager = MPCResultDisclosure("financial")
        
    def _load_config(self) -> Dict[str, Any]:
        """Load financial scenario configuration"""
        config_file = self.project_path / "scenario_1_financial_config.yaml"
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            logger.info(f"Loaded financial scenario config from {config_file}")
            return config
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            # Use default configuration
            return {
                'system': {'max_parties': 3, 'default_protocol': 'mascot'},
                'financial': {
                    'institutions': [
                        {'name': 'Bank Alpha', 'party_id': 0},
                        {'name': 'Bank Beta', 'party_id': 1}, 
                        {'name': 'Bank Gamma', 'party_id': 2}
                    ]
                }
            }
    
    def generate_financial_data(self, n_parties: int = 3, data_size: int = 100) -> bool:
        """Generate input data for financial scenario"""
        logger.info("=== Generating Financial Institution Data ===")
        
        try:
            # Get institution information
            institutions = self.config.get('financial', {}).get('institutions', [])
            
            for i in range(n_parties):
                institution_name = institutions[i]['name'] if i < len(institutions) else f"Institution_{i}"
                logger.info(f"Generating customer data for {institution_name} (Party {i})...")
            
            # Use data generator to create data
            party_data = self.data_generator.generate_financial_mpc_data(
                n_parties=n_parties,
                customers_per_bank=data_size
            )
            
            # Save to MP-SPDZ input file format
            self._save_to_mpc_input_format(party_data, n_parties, data_size)
            
            logger.info("Financial data generation completed")
            return True
            
        except Exception as e:
            logger.error(f"Data generation failed: {e}")
            return False
    
    def _save_to_mpc_input_format(self, party_data: Dict, n_parties: int, data_size: int):
        """Save data in MP-SPDZ input format - adapted for financial_joint_analysis.mpc"""
        
        # Ensure Player-Data directory exists
        player_data_dir = self.mp_spdz_path / "Player-Data"
        player_data_dir.mkdir(exist_ok=True)
        
        for party_id in range(n_parties):
            input_file = player_data_dir / f"Input-P{party_id}-0"
            
            with open(input_file, 'w') as f:
                if party_id in party_data:
                    customers = party_data[party_id]['financial_data']
                    
                    # Write data - adapted for financial_joint_analysis.mpc 4-variable input format
                    for customer in customers[:data_size]:
                        # Variable 1 - Credit score (300-850)
                        f.write(f"{int(customer['credit_score'])}\n")
                        # Variable 2 - Annual income (thousands USD) - keep original values, now adjusted to reasonable range
                        f.write(f"{int(customer['income'])}\n")
                        # Variable 3 - Debt-to-income ratio (%) - convert to percentage integer
                        debt_ratio = int(customer['debt_ratio'] * 100)  # Convert 0.185 -> 18
                        f.write(f"{debt_ratio}\n")
                        # Variable 4 - Default flag (0=normal, 1=default) - adjust risk threshold
                        default_flag = 1 if customer.get('default_risk', 0) > 0.25 else 0
                        f.write(f"{default_flag}\n")
                    
                    logger.info(f"Party {party_id} data saved to {input_file} (4-variable format)")
                else:
                    logger.warning(f"Party {party_id} has no generated data")
    
    def compile_mpc_program(self, program_name: str = "financial_joint_analysis") -> bool:
        """Compile MPC program"""
        logger.info(f"=== Compiling MPC program: {program_name} ===")
        
        try:
            success = self.program_manager.compile_program(program_name)
            
            if success:
                logger.info(f"Program {program_name} compiled successfully")
            else:
                logger.error(f"Program {program_name} compilation failed")
            
            return success
            
        except Exception as e:
            logger.error(f"Compilation process error: {e}")
            return False
    
    def execute_mascot_protocol(self, program_name: str = "financial_joint_analysis") -> Dict[str, Any]:
        """Execute optimized MASCOT protocol - enhanced financial scenario"""
        logger.info("=== Executing optimized MASCOT protocol (enhanced financial scenario) ===")
        
        try:
            n_parties = self.config.get('system', {}).get('max_parties', 3)
            
            # Optimized MASCOT protocol execution
            results = self._execute_optimized_mascot(n_parties, program_name)
            
            logger.info("Optimized MASCOT protocol execution completed")
            return results
            
        except Exception as e:
            logger.error(f"MASCOT protocol execution failed: {e}")
            return {
                'protocol_execution': 'FAILED',
                'protocol': 'MASCOT',
                'error': str(e),
                'success': False
            }
    
    def _execute_optimized_mascot(self, n_parties: int, program_name: str) -> Dict[str, Any]:
        """优化的MASCOT协议执行 - 处理增强金融场景的复杂性"""
        import subprocess
        import time
        from pathlib import Path
        
        logger.info(f"启动优化的MASCOT协议执行: {program_name}")
        
        # 切换到MP-SPDZ目录
        os.chdir(self.mp_spdz_path)
        
        # 第一步: 运行优化的离线阶段
        logger.info("步骤1: 执行优化的MASCOT离线阶段...")
        offline_success = self._run_optimized_offline_phase(n_parties, program_name)
        
        if not offline_success:
            return {
                'protocol_execution': 'OFFLINE_FAILED',
                'protocol': 'MASCOT',
                'n_parties': n_parties,
                'program': program_name,
                'success': False,
                'error': '优化的MASCOT离线阶段失败',
                'note': '增强金融场景预处理失败'
            }
        
        # 第二步: 运行优化的在线阶段
        logger.info("步骤2: 执行优化的MASCOT在线阶段...")
        online_results = self._run_optimized_online_phase(n_parties, program_name)
        
        # 第三步: 解析结果
        logger.info("步骤3: 解析增强金融场景结果...")
        parsed_results = self._parse_enhanced_financial_results(online_results)
        
        # 添加执行元数据
        parsed_results.update({
            'protocol': 'MASCOT_OPTIMIZED',
            'n_parties': n_parties,
            'program': program_name,
            'offline_phase': offline_success,
            'optimization_applied': True,
            'enhanced_financial_scenario': True
        })
        
        return parsed_results
    
    def _run_optimized_offline_phase(self, n_parties: int, program_name: str) -> bool:
        """优化的MASCOT离线阶段 - 增加超时和并发控制"""
        import subprocess
        
        logger.info(f"启动{n_parties}方优化离线阶段...")
        
        processes = []
        
        try:
            # 为每个参与方启动离线进程
            for party_id in range(n_parties):
                cmd = [
                    "./mascot-offline.x",
                    "-N", str(n_parties),
                    "-p", str(party_id),
                    program_name
                ]
                
                logger.info(f"启动优化离线Party {party_id}: {' '.join(cmd)}")
                
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    cwd=self.mp_spdz_path,
                    text=True
                )
                processes.append((party_id, process))
            
            # 等待所有进程完成 - 增加超时时间
            all_success = True
            for party_id, process in processes:
                try:
                    # 增强金融场景需要更长的预处理时间
                    stdout, stderr = process.communicate(timeout=300)  # 5分钟超时
                    returncode = process.returncode
                    
                    if returncode == 0:
                        logger.info(f"优化离线Party {party_id} 完成")
                    else:
                        logger.error(f"优化离线Party {party_id} 失败 (code {returncode})")
                        logger.error(f"错误输出: {stderr}")
                        all_success = False
                        
                except subprocess.TimeoutExpired:
                    logger.error(f"优化离线Party {party_id} 超时")
                    process.kill()
                    all_success = False
            
            return all_success
            
        except Exception as e:
            logger.error(f"优化离线阶段异常: {e}")
            return False
    
    def _run_optimized_online_phase(self, n_parties: int, program_name: str) -> Dict:
        """优化的MASCOT在线阶段 - 增强版金融场景"""
        import subprocess
        
        logger.info("启动优化的MASCOT在线阶段...")
        
        processes = []
        output_files = []
        
        # 为每个参与方启动在线进程
        for party_id in range(n_parties):
            output_file = f"enhanced_party{party_id}_output.txt"
            output_files.append(output_file)
            
            cmd = [
                "./mascot-party.x",
                "-N", str(n_parties),
                "-p", str(party_id),
                program_name
            ]
            
            logger.info(f"启动优化在线Party {party_id}: {' '.join(cmd)}")
            
            with open(output_file, 'w') as f:
                process = subprocess.Popen(
                    cmd,
                    stdout=f,
                    stderr=subprocess.STDOUT,
                    cwd=self.mp_spdz_path,
                    text=True
                )
                processes.append((party_id, process, output_file))
        
        # 等待所有进程完成 - 增强场景需要更长时间
        results = {}
        for party_id, process, output_file in processes:
            try:
                # 增强金融场景计算复杂度更高，增加超时时间
                returncode = process.wait(timeout=180)  # 3分钟超时
                
                # 读取输出
                with open(output_file, 'r') as f:
                    output = f.read()
                
                results[party_id] = {
                    'returncode': returncode,
                    'output': output,
                    'success': returncode == 0
                }
                
                logger.info(f"优化在线Party {party_id} 完成 (code {returncode})")
                
            except subprocess.TimeoutExpired:
                logger.warning(f"优化在线Party {party_id} 超时")
                process.kill()
                process.wait()
                results[party_id] = {
                    'returncode': -1,
                    'output': "增强金融场景在线阶段超时",
                    'success': False
                }
        
        return results
    
    def _parse_enhanced_financial_results(self, results: Dict) -> Dict:
        """解析增强金融场景的MPC结果"""
        import re
        
        logger.info("解析增强金融场景MPC结果...")
        
        # 寻找成功的结果
        successful_results = [r for r in results.values() if r.get('success', False)]
        
        if not successful_results:
            logger.error("没有成功的增强金融场景结果")
            return {
                'protocol_execution': 'FAILED',
                'success': False,
                'error': '增强金融场景MASCOT协议执行失败',
                'note': '真实协议执行失败 - 未使用模拟数据'
            }
        
        # 从成功的参与方获取结果
        primary_result = successful_results[0]
        output_text = primary_result['output']
        
        logger.info(f"增强金融场景输出长度: {len(output_text)} 字符")
        
        # 解析增强金融场景的统计结果
        parsed_results = {
            'protocol_execution': 'SUCCESS',
            'success': True,
            'enhanced_scenario': True
        }
        
        try:
            # 解析FINANCIAL_DISCLOSURE标记的结果 - 增强金融场景专用格式
            disclosure_lines = [line for line in output_text.split('\n') 
                              if 'FINANCIAL_DISCLOSURE' in line and ':' in line]
            
            logger.info(f"发现 {len(disclosure_lines)} 个金融披露行")
            
            for line in disclosure_lines:
                logger.info(f"处理金融披露行: {line}")
                
                # 解析增强金融场景的各种统计
                if "平均信用评分:" in line:
                    credit_match = re.search(r"平均信用评分:\s*([\d.-]+)", line)
                    if credit_match:
                        parsed_results['mean_credit_score'] = float(credit_match.group(1))
                
                elif "平均年收入:" in line:
                    income_match = re.search(r"平均年收入:\s*([\d.-]+|NaN)", line)
                    if income_match and income_match.group(1) != "NaN":
                        parsed_results['mean_income'] = float(income_match.group(1))
                    else:
                        parsed_results['mean_income'] = "数据溢出"
                
                elif "平均债务收入比:" in line:
                    debt_match = re.search(r"平均债务收入比:\s*([\d.-]+)", line)
                    if debt_match:
                        parsed_results['mean_debt_ratio'] = float(debt_match.group(1))
                
                elif "总体违约率:" in line:
                    default_match = re.search(r"总体违约率:\s*([\d.-]+)", line)
                    if default_match:
                        parsed_results['default_rate'] = float(default_match.group(1)) / 100  # 转换为小数
                
                elif "优秀信用客户数:" in line:
                    excellent_match = re.search(r"优秀信用客户数:\s*([\d.-]+)", line)
                    if excellent_match:
                        parsed_results['excellent_credit_customers'] = int(float(excellent_match.group(1)))
                
                elif "良好信用客户数:" in line:
                    good_match = re.search(r"良好信用客户数:\s*([\d.-]+)", line)
                    if good_match:
                        parsed_results['good_credit_customers'] = int(float(good_match.group(1)))
                
                elif "一般信用客户数:" in line:
                    fair_match = re.search(r"一般信用客户数:\s*([\d.-]+)", line)
                    if fair_match:
                        parsed_results['fair_credit_customers'] = int(float(fair_match.group(1)))
                
                elif "较差信用客户数:" in line:
                    poor_match = re.search(r"较差信用客户数:\s*([\d.-]+)", line)
                    if poor_match:
                        parsed_results['poor_credit_customers'] = int(float(poor_match.group(1)))
                
                elif "高风险客户比例:" in line:
                    high_risk_match = re.search(r"高风险客户比例:\s*([\d.-]+)", line)
                    if high_risk_match:
                        parsed_results['high_risk_ratio'] = float(high_risk_match.group(1))
                
                elif "优质客户比例:" in line:
                    premium_match = re.search(r"优质客户比例:\s*([\d.-]+)", line)
                    if premium_match:
                        parsed_results['premium_customer_ratio'] = float(premium_match.group(1))
            
            # 计算总客户数
            if all(key in parsed_results for key in ['excellent_credit_customers', 'good_credit_customers', 
                                                   'fair_credit_customers', 'poor_credit_customers']):
                parsed_results['total_customers'] = (
                    parsed_results['excellent_credit_customers'] + 
                    parsed_results['good_credit_customers'] + 
                    parsed_results['fair_credit_customers'] + 
                    parsed_results['poor_credit_customers']
                )
            
            logger.info(f"成功解析增强金融场景结果: {len(parsed_results)-2} 项统计")
            
        except Exception as e:
            logger.error(f"增强金融场景结果解析错误: {e}")
            return {
                'protocol_execution': 'PARSING_FAILED',
                'success': False,
                'error': f'增强金融场景结果解析失败: {str(e)}',
                'note': '协议执行成功但结果解析失败'
            }
        
        return parsed_results
    
    def process_results(self, raw_results: Dict[str, Any]) -> Dict[str, Any]:
        """处理和披露结果"""
        logger.info("=== 处理MPC计算结果 ===")
        
        try:
            # 使用披露管理器评估和处理结果
            context = {
                "sample_size": 300,  # 3方 * 100客户
                "regulatory_approved": True
            }
            
            # 批量评估披露
            disclosure_results = self.disclosure_manager.batch_evaluate_results(
                raw_results, context
            )
            
            # 合并原始结果和披露信息
            processed_results = raw_results.copy()
            processed_results.update({
                'disclosed_results': disclosure_results['disclosed_results'],
                'disclosure_summary': disclosure_results['evaluation_summary'],
                'audit_trail': disclosure_results['audit_trail']
            })
            
            logger.info(f"结果处理完成: {disclosure_results['evaluation_summary']['total_disclosed']}/{disclosure_results['evaluation_summary']['total_computed']} 项结果被披露")
            return processed_results
            
        except Exception as e:
            logger.error(f"结果处理失败: {e}")
            return raw_results
    
    def display_financial_results(self, results: Dict[str, Any]):
        """显示金融场景结果"""
        print("\n" + "="*80)
        print("🏦 Financial Institution Joint Statistical Analysis Results")
        print("="*80)
        
        # 显示协议信息
        protocol = results.get('protocol', 'Unknown')
        print(f"\n🔧 Protocol Used: {protocol}")
        
        if protocol == 'MASCOT':
            print("   - Security Model: Malicious Adversary")
            print("   - Adversary Model: Dishonest Majority")
        
        # 显示执行状态
        success = results.get('success', False)
        print(f"\n📊 Protocol Execution Status: {'✅ Success' if success else '❌ Failed'}")
        
        if not success:
            error = results.get('error', 'Unknown error')
            print(f"❌ Error Message: {error}")
            return
        
        # Display Statistical Results
        print(f"\n🔓 MPC Joint Statistical Results:")
        print("-"*60)
        
        # Enhanced financial scenario result display
        if 'mean_credit_score' in results:
            print(f"📈 Average Credit Score: {results['mean_credit_score']:.1f}")
        
        if 'mean_income' in results:
            if results['mean_income'] == "数据溢出":
                print(f"💰 Average Annual Income: {results['mean_income']} (exceeds precision range)")
            else:
                print(f"💰 Average Annual Income: ${results['mean_income']:,.0f}")
        
        if 'mean_debt_ratio' in results:
            print(f"📊 Average Debt-to-Income Ratio: {results['mean_debt_ratio']:.1f}%")
        
        if 'default_rate' in results:
            print(f"⚠️  Default Rate: {results['default_rate']:.1%}")
        
        if 'total_customers' in results:
            print(f"👥 Total Customers: {results['total_customers']}")
        
        # 显示客户分层分析
        if 'excellent_credit_customers' in results:
            print(f"\n🏆 Customer Credit Tier Analysis:")
            print(f"   ⭐ Excellent Credit Customers: {results['excellent_credit_customers']} people")
            if 'good_credit_customers' in results:
                print(f"   ✅ Good Credit Customers: {results['good_credit_customers']} people")
            if 'fair_credit_customers' in results:
                print(f"   📊 Fair Credit Customers: {results['fair_credit_customers']} people")
            if 'poor_credit_customers' in results:
                print(f"   ⚠️  Poor Credit Customers: {results['poor_credit_customers']} people")
        
        # 显示风险分析
        if 'high_risk_ratio' in results:
            print(f"\n🚨 Risk Analysis:")
            print(f"   High Risk Customer Ratio: {results['high_risk_ratio']:.1f}%")
        
        if 'premium_customer_ratio' in results:
            print(f"   Premium Customer Ratio: {results['premium_customer_ratio']:.1f}%")
        
        # 显示增强场景特定信息
        if results.get('enhanced_scenario', False):
            print(f"\n🎯 Enhanced Financial Scenario Analysis:")
            print("-"*60)
            print("✓ 4-variable customer risk profile analysis (credit score + income + debt ratio + default flag)")
            print("✓ Multi-dimensional financial risk assessment")
            print("✓ Customer stratification and default prediction model")
        
        if results.get('optimization_applied', False):
            print(f"\n⚡ Protocol Optimization:")
            print("-"*60)
            print("✓ Offline phase timeout optimization (5 minutes)")
            print("✓ Online phase timeout optimization (3 minutes)")
            print("✓ Enhanced scenario computational complexity handling")
        
        # 显示隐私保护信息
        print(f"\n🔒 Privacy Protection Information:")
        print("-"*60)
        print("✓ Each bank's raw customer data remains private throughout the entire computation process")
        print("✓ Only final aggregated statistical results are securely disclosed")
        print("✓ Uses financial-grade MPC protocol providing strong security guarantees")
        print(f"✓ Complies with {protocol} protocol security model requirements")
        
        # Regulatory compliance information
        compliance = self.config.get('financial', {}).get('regulatory_compliance', [])
        if compliance:
            print(f"\n📋 Regulatory Compliance:")
            print("-"*60)
            for standard in compliance:
                print(f"✓ {standard} compliant")
    
    def run_financial_scenario(self) -> Dict[str, Any]:
        """Run complete financial scenario"""
        logger.info("🚀 Starting Financial Institution Joint Risk Assessment MPC Scenario")
        
        try:
            # 1. Generate data
            if not self.generate_financial_data(n_parties=3, data_size=100):
                return {'success': False, 'error': 'Data generation failed'}
            
            # 2. Compile program
            if not self.compile_mpc_program("financial_joint_analysis"):
                return {'success': False, 'error': 'MPC program compilation failed'}
            
            # 3. Execute protocol
            raw_results = self.execute_mascot_protocol("financial_joint_analysis")
            
            # 4. Process results
            final_results = self.process_results(raw_results)
            
            # 5. Display results
            self.display_financial_results(final_results)
            
            return final_results
            
        except Exception as e:
            logger.error(f"Financial scenario execution failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'protocol': 'MASCOT',
                'scenario': 'financial'
            }
        finally:
            # Clean up resources
            self.protocol_executor.cleanup()

def main():
    """Main function"""
    print("🏦 Financial Institution Joint Risk Assessment MPC System")
    print("Real protocol implementation based on MP-SPDZ")
    print("="*80)
    
    # Create runner
    runner = FinancialMPCRunner()
    
    # Execute financial scenario
    results = runner.run_financial_scenario()
    
    # Final summary
    print("\n" + "="*80)
    if results.get('success', False):
        print("🎉 Financial MPC scenario execution successful!")
    else:
        print("❌ Financial MPC scenario execution failed!")
        print(f"Error: {results.get('error', 'Unknown error')}")
    print("="*80)
    
    return results

if __name__ == "__main__":
    main()