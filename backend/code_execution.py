import subprocess
import tempfile
import os
import time
from typing import Tuple
import asyncio

class CodeExecutor:
    """Execute code in various languages"""
    
    def __init__(self):
        self.language_configs = {
            'javascript': {
                'extension': '.js',
                'command': ['node'],
                'timeout': 30
            },
            'typescript': {
                'extension': '.ts',
                'command': ['ts-node'],
                'timeout': 30
            },
            'python': {
                'extension': '.py',
                'command': ['python3'],
                'timeout': 30
            },
            'java': {
                'extension': '.java',
                'command': ['java'],
                'timeout': 30,
                'compile': ['javac']
            },
            'cpp': {
                'extension': '.cpp',
                'command': ['./a.out'],
                'timeout': 30,
                'compile': ['g++', '-o', 'a.out']
            },
            'c': {
                'extension': '.c',
                'command': ['./a.out'],
                'timeout': 30,
                'compile': ['gcc', '-o', 'a.out']
            },
            'go': {
                'extension': '.go',
                'command': ['go', 'run'],
                'timeout': 30
            },
            'rust': {
                'extension': '.rs',
                'command': ['./main'],
                'timeout': 30,
                'compile': ['rustc', '-o', 'main']
            },
            'ruby': {
                'extension': '.rb',
                'command': ['ruby'],
                'timeout': 30
            },
            'php': {
                'extension': '.php',
                'command': ['php'],
                'timeout': 30
            },
            'swift': {
                'extension': '.swift',
                'command': ['swift'],
                'timeout': 30
            },
            'kotlin': {
                'extension': '.kt',
                'command': ['kotlin'],
                'timeout': 30,
                'compile': ['kotlinc', '-include-runtime', '-d', 'app.jar']
            },
            'r': {
                'extension': '.r',
                'command': ['Rscript'],
                'timeout': 30
            },
            'bash': {
                'extension': '.sh',
                'command': ['bash'],
                'timeout': 30
            },
            'sql': {
                'extension': '.sql',
                'command': ['psql', '-U', 'postgres', '-f'],
                'timeout': 30,
                'note': 'Requires PostgreSQL installed'
            },
            'postgresql': {
                'extension': '.sql',
                'command': ['psql', '-U', 'postgres', '-f'],
                'timeout': 30,
                'note': 'PostgreSQL specific'
            }
        }
    
    def check_runtime_available(self, language: str) -> Tuple[bool, str]:
        """Check if the runtime for a language is available"""
        runtime_checks = {
            'typescript': 'ts-node',
            'ruby': 'ruby',
            'php': 'php',
            'r': 'Rscript',
            'swift': 'swift',
            'kotlin': 'kotlin',
            'sql': 'psql',
            'postgresql': 'psql'
        }
        
        if language not in runtime_checks:
            return True, ""  # No check needed for these languages
        
        command = runtime_checks[language]
        try:
            result = subprocess.run(['which', command], capture_output=True, timeout=1)
            if result.returncode == 0:
                return True, ""
            else:
                install_msg = {
                    'typescript': 'npm install -g typescript ts-node',
                    'ruby': 'apt-get install ruby',
                    'php': 'apt-get install php',
                    'r': 'apt-get install r-base',
                    'swift': 'Download from swift.org',
                    'kotlin': 'Download from kotlinlang.org',
                    'sql': 'apt-get install postgresql-client',
                    'postgresql': 'apt-get install postgresql-client'
                }
                return False, f"{command} not found. Install with: {install_msg.get(language, 'package manager')}"
        except Exception:
            return False, f"Could not verify {command} installation"

    async def execute(self, language: str, code: str, stdin: str = None) -> Tuple[str, str, int, float]:
        """Execute code and return output, error, exit code, and execution time"""
        
        if language not in self.language_configs:
            return "", f"Language '{language}' is not supported. See /app/LANGUAGE_SUPPORT.md for all supported languages.", 1, 0.0
        
        # Check if runtime is available
        available, error_msg = self.check_runtime_available(language)
        if not available:
            return "", f"Runtime not available: {error_msg}\\n\\nThis language is supported but needs to be installed. See /app/LANGUAGE_SUPPORT.md for installation instructions.", 1, 0.0
        
        config = self.language_configs[language]
        start_time = time.time()
        
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                # Write code to file
                filename = f"main{config['extension']}"
                filepath = os.path.join(tmpdir, filename)
                
                with open(filepath, 'w') as f:
                    f.write(code)
                
                # Compile if needed
                if 'compile' in config:
                    compile_cmd = config['compile'] + [filepath]
                    if language == 'java':
                        compile_cmd = config['compile'] + [filepath]
                    
                    compile_process = await asyncio.create_subprocess_exec(
                        *compile_cmd,
                        cwd=tmpdir,
                        stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.PIPE
                    )
                    
                    try:
                        compile_stdout, compile_stderr = await asyncio.wait_for(
                            compile_process.communicate(),
                            timeout=config['timeout']
                        )
                        
                        if compile_process.returncode != 0:
                            error = compile_stderr.decode('utf-8', errors='replace')
                            execution_time = time.time() - start_time
                            return "", f"Compilation error:\n{error}", compile_process.returncode, execution_time
                    except asyncio.TimeoutError:
                        compile_process.kill()
                        return "", "Compilation timeout", 1, config['timeout']
                
                # Execute code
                if language == 'java':
                    # Java needs special handling
                    classname = os.path.splitext(filename)[0]
                    run_cmd = ['java', classname]
                else:
                    run_cmd = config['command'] + [filepath] if language != 'cpp' and language != 'c' and language != 'rust' else config['command']
                
                process = await asyncio.create_subprocess_exec(
                    *run_cmd,
                    cwd=tmpdir,
                    stdin=asyncio.subprocess.PIPE if stdin else None,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                
                try:
                    stdout, stderr = await asyncio.wait_for(
                        process.communicate(input=stdin.encode() if stdin else None),
                        timeout=config['timeout']
                    )
                    
                    execution_time = time.time() - start_time
                    output = stdout.decode('utf-8', errors='replace')
                    error = stderr.decode('utf-8', errors='replace')
                    
                    return output, error if error else None, process.returncode, execution_time
                    
                except asyncio.TimeoutError:
                    process.kill()
                    execution_time = time.time() - start_time
                    return "", "Execution timeout (30s limit)", 1, execution_time
        
        except Exception as e:
            execution_time = time.time() - start_time
            return "", f"Execution error: {str(e)}", 1, execution_time

# Singleton instance
code_executor = CodeExecutor()