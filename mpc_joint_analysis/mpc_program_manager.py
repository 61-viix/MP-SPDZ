#!/usr/bin/env python3
"""
MPC Program Manager
Manage compilation, execution and result handling of basic MPC programs and scenario-specific programs
"""

import os
import subprocess
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import json
import tempfile

logger = logging.getLogger(__name__)

class MPCProgramManager:
    """MPC Program Manager - responsible for MPC program lifecycle management"""
    
    def __init__(self, mp_spdz_path: str = "/mnt/c/Users/Lenovo/source/repos/MP-SPDZ"):
        self.mp_spdz_path = Path(mp_spdz_path)
        self.programs_source = self.mp_spdz_path / "Programs" / "Source"
        self.programs_bytecode = self.mp_spdz_path / "Programs" / "Bytecode"
        self.joint_analysis_path = self.mp_spdz_path / "mpc_joint_analysis"
        
        # Basic MPC program mapping
        self.base_programs = {
            'statistics': 'joint_statistics',
            'regression': 'joint_regression',
            'clustering': 'joint_clustering',
            'ml': 'privacy_preserving_ml',
            'aggregation': 'secure_aggregation'
        }
        
        # Scenario-specific program mapping
        self.scenario_programs = {
            'financial': 'financial_risk_analysis',
            'medical': 'medical_research_analysis'
        }
        
    def ensure_program_exists(self, program_name: str) -> bool:
        """Ensure MPC program file exists"""
        
        # Check basic programs
        base_program_path = self.joint_analysis_path / "mpc_programs" / f"{program_name}.mpc"
        if base_program_path.exists():
            return True
            
        # Check scenario programs
        scenario_program_path = self.programs_source / f"{program_name}.mpc"
        if scenario_program_path.exists():
            return True
            
        logger.error(f"MPC program not found: {program_name}")
        return False
    
    def copy_program_to_source(self, program_name: str) -> bool:
        """Copy basic MPC program to MP-SPDZ source directory"""
        
        try:
            # Source file path
            src_path = self.joint_analysis_path / "mpc_programs" / f"{program_name}.mpc"
            # Destination path
            dst_path = self.programs_source / f"{program_name}.mpc"
            
            if not src_path.exists():
                logger.error(f"Source program not found: {src_path}")
                return False
                
            # Copy file
            import shutil
            shutil.copy2(src_path, dst_path)
            logger.info(f"Copied {src_path} to {dst_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to copy program {program_name}: {e}")
            return False
    
    def compile_program(self, program_name: str, field_size: int = 64) -> Tuple[bool, str]:
        """Compile MPC program"""
        
        logger.info(f"Compiling MPC program: {program_name}")
        
        try:
            # Ensure program exists in source directory
            program_path = self.programs_source / f"{program_name}.mpc"
            if not program_path.exists():
                # Try to copy from basic programs
                if not self.copy_program_to_source(program_name):
                    return False, f"Program {program_name} not found and cannot be copied"
            
            # Compilation command
            cmd = [
                "python3", "compile.py",
                program_name,
                "-g", str(field_size)
            ]
            
            # Execute compilation
            result = subprocess.run(
                cmd,
                cwd=self.mp_spdz_path,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                logger.info(f"Successfully compiled {program_name}")
                logger.debug(f"Compile output: {result.stdout}")
                return True, result.stdout
            else:
                logger.error(f"Compilation failed for {program_name}")
                logger.error(f"Error output: {result.stderr}")
                return False, result.stderr
                
        except subprocess.TimeoutExpired:
            logger.error(f"Compilation timeout for {program_name}")
            return False, "Compilation timeout"
        except Exception as e:
            logger.error(f"Compilation error for {program_name}: {e}")
            return False, str(e)
    
    def is_program_compiled(self, program_name: str) -> bool:
        """Check if program is compiled"""
        bytecode_path = self.programs_bytecode / f"{program_name}-0.bc"
        return bytecode_path.exists()
    
    def get_program_dependencies(self, program_name: str) -> List[str]:
        """Get list of basic programs that the program depends on"""
        
        # Dependency relationships for scenario programs
        dependencies = {
            'financial_risk_analysis': ['joint_statistics', 'joint_regression'],
            'medical_research_analysis': ['joint_statistics', 'joint_regression']
        }
        
        return dependencies.get(program_name, [])
    
    def ensure_dependencies_compiled(self, program_name: str) -> Tuple[bool, List[str]]:
        """Ensure all dependencies of the program are compiled"""
        
        dependencies = self.get_program_dependencies(program_name)
        failed_deps = []
        
        for dep in dependencies:
            if not self.is_program_compiled(dep):
                logger.info(f"Compiling dependency: {dep}")
                success, error = self.compile_program(dep)
                if not success:
                    failed_deps.append(dep)
                    logger.error(f"Failed to compile dependency {dep}: {error}")
        
        return len(failed_deps) == 0, failed_deps
    
    def prepare_program_for_execution(self, program_name: str) -> Tuple[bool, str]:
        """Prepare program for execution - compile program and dependencies"""
        
        logger.info(f"Preparing program for execution: {program_name}")
        
        try:
            # 1. Check and compile dependencies
            deps_ok, failed_deps = self.ensure_dependencies_compiled(program_name)
            if not deps_ok:
                return False, f"Failed to compile dependencies: {failed_deps}"
            
            # 2. Check if main program is compiled
            if not self.is_program_compiled(program_name):
                success, error = self.compile_program(program_name)
                if not success:
                    return False, f"Failed to compile main program: {error}"
            
            logger.info(f"Program {program_name} ready for execution")
            return True, "Program prepared successfully"
            
        except Exception as e:
            logger.error(f"Failed to prepare program {program_name}: {e}")
            return False, str(e)
    
    def create_input_data_file(self, party_id: int, data: Dict[str, Any], 
                              program_name: str) -> Tuple[bool, str]:
        """Create input data file for specific party"""
        
        try:
            # Create input file path
            input_file = self.mp_spdz_path / f"Player-Data/Input-P{party_id}-0"
            
            # Ensure directory exists
            input_file.parent.mkdir(exist_ok=True)
            
            # Format data according to program type
            formatted_data = self._format_input_data(data, program_name)
            
            # Write to file
            with open(input_file, 'w') as f:
                f.write(formatted_data)
            
            logger.info(f"Created input file for Party {party_id}: {input_file}")
            return True, str(input_file)
            
        except Exception as e:
            logger.error(f"Failed to create input file for Party {party_id}: {e}")
            return False, str(e)
    
    def _format_input_data(self, data: Dict[str, Any], program_name: str) -> str:
        """Format input data to MP-SPDZ format"""
        
        if program_name in ['joint_statistics', 'financial_risk_analysis']:
            # Data format for statistical programs
            lines = []
            if 'values' in data:
                for value in data['values']:
                    lines.append(str(float(value)))
            return '\n'.join(lines)
            
        elif program_name in ['joint_regression', 'medical_research_analysis']:
            # Data format for regression programs
            lines = []
            if 'features' in data and 'targets' in data:
                # Write feature data first
                for features in data['features']:
                    for feature in features:
                        lines.append(str(float(feature)))
                # Then write target data
                for target in data['targets']:
                    lines.append(str(float(target)))
            return '\n'.join(lines)
        
        else:
            # Default format - simple numeric list
            lines = []
            for key, values in data.items():
                if isinstance(values, (list, tuple)):
                    for value in values:
                        lines.append(str(float(value)))
                else:
                    lines.append(str(float(values)))
            return '\n'.join(lines)
    
    def cleanup_program_files(self, program_name: str):
        """Clean up temporary files related to the program"""
        
        try:
            # Clean up input files
            for i in range(10):  # Support up to 10 parties
                input_file = self.mp_spdz_path / f"Player-Data/Input-P{i}-0"
                if input_file.exists():
                    input_file.unlink()
                    
            logger.info(f"Cleaned up temporary files for {program_name}")
            
        except Exception as e:
            logger.warning(f"Failed to cleanup files for {program_name}: {e}")
    
    def get_available_programs(self) -> Dict[str, List[str]]:
        """Get all available MPC programs"""
        
        available = {
            'base_programs': [],
            'scenario_programs': []
        }
        
        # Check basic programs
        base_dir = self.joint_analysis_path / "mpc_programs"
        if base_dir.exists():
            for program_file in base_dir.glob("*.mpc"):
                available['base_programs'].append(program_file.stem)
        
        # Check scenario programs
        for program_file in self.programs_source.glob("*_analysis.mpc"):
            available['scenario_programs'].append(program_file.stem)
        
        return available

if __name__ == "__main__":
    # Test program manager
    logging.basicConfig(level=logging.INFO,
                       format='%(asctime)s - %(levelname)s - %(message)s')
    
    manager = MPCProgramManager()
    
    # Test compiling basic programs
    programs_to_test = ['joint_statistics', 'joint_regression']
    
    for program in programs_to_test:
        print(f"\\nTesting {program}:")
        
        # Prepare program
        success, message = manager.prepare_program_for_execution(program)
        print(f"Preparation: {'SUCCESS' if success else 'FAILED'} - {message}")
        
        # Check compilation status
        compiled = manager.is_program_compiled(program)
        print(f"Compiled: {'YES' if compiled else 'NO'}")
    
    # Display available programs
    available = manager.get_available_programs()
    print(f"\\nAvailable programs: {available}")