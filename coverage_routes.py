import os
import subprocess
import json
from flask import Blueprint, jsonify, send_from_directory
from datetime import datetime

coverage_bp = Blueprint('coverage', __name__, url_prefix='/api/coverage')


@coverage_bp.route('/run', methods=['POST'])
def run_coverage():
    """
    Run code coverage analysis
    ---
    tags:
      - Coverage
    responses:
      200:
        description: Coverage analysis completed successfully
        schema:
          type: object
          properties:
            status:
              type: string
            message:
              type: string
            timestamp:
              type: string
            summary:
              type: object
    """
    try:
        # Run pytest with coverage
        result = subprocess.run(
            ['python', '-m', 'pytest', '--cov=.', '--cov-report=term', '--cov-report=html', '--cov-report=json', '-v'],
            capture_output=True,
            text=True,
            cwd=os.path.dirname(os.path.abspath(__file__))
        )
        
        # Parse the JSON coverage report
        coverage_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coverage.json')
        
        summary = {
            'total_lines': 0,
            'covered_lines': 0,
            'coverage_percent': 0,
            'files': {}
        }
        
        if os.path.exists(coverage_file):
            with open(coverage_file, 'r') as f:
                coverage_data = json.load(f)
                
                # Extract summary information
                summary['total_lines'] = coverage_data.get('totals', {}).get('num_statements', 0)
                summary['covered_lines'] = coverage_data.get('totals', {}).get('covered_lines', 0)
                summary['coverage_percent'] = coverage_data.get('totals', {}).get('percent_covered', 0)
                
                # Extract file-specific coverage
                files_data = coverage_data.get('files', {})
                for file_path, file_data in files_data.items():
                    file_name = os.path.basename(file_path)
                    summary['files'][file_name] = {
                        'lines_covered': file_data.get('summary', {}).get('covered_lines', 0),
                        'total_lines': file_data.get('summary', {}).get('num_statements', 0),
                        'percent': file_data.get('summary', {}).get('percent_covered', 0)
                    }
        
        return jsonify({
            'status': 'success',
            'message': 'Coverage analysis completed',
            'timestamp': datetime.now().isoformat(),
            'summary': summary,
            'terminal_output': result.stdout,
            'html_report_available': True,
            'html_report_url': '/api/coverage/html'
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error running coverage analysis: {str(e)}'
        }), 500


@coverage_bp.route('/summary', methods=['GET'])
def get_coverage_summary():
    """
    Get coverage summary from last run
    ---
    tags:
      - Coverage
    responses:
      200:
        description: Coverage summary
        schema:
          type: object
          properties:
            status:
              type: string
            summary:
              type: object
    """
    try:
        coverage_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coverage.json')
        
        if not os.path.exists(coverage_file):
            return jsonify({
                'status': 'not_found',
                'message': 'No coverage report found. Run coverage analysis first.',
                'run_url': '/api/coverage/run'
            }), 404
        
        with open(coverage_file, 'r') as f:
            coverage_data = json.load(f)
            
            summary = {
                'total_lines': coverage_data.get('totals', {}).get('num_statements', 0),
                'covered_lines': coverage_data.get('totals', {}).get('covered_lines', 0),
                'missing_lines': coverage_data.get('totals', {}).get('missing_lines', 0),
                'coverage_percent': coverage_data.get('totals', {}).get('percent_covered', 0),
                'branches_covered': coverage_data.get('totals', {}).get('covered_branches', 0),
                'total_branches': coverage_data.get('totals', {}).get('num_branches', 0),
                'branch_percent': coverage_data.get('totals', {}).get('percent_covered_branches', 0),
                'files': {}
            }
            
            # Extract file-specific coverage
            files_data = coverage_data.get('files', {})
            for file_path, file_data in files_data.items():
                # Only include Python files from the main app
                if file_path.endswith('.py') and not file_path.startswith('tests/'):
                    file_name = os.path.basename(file_path)
                    summary['files'][file_name] = {
                        'lines_covered': file_data.get('summary', {}).get('covered_lines', 0),
                        'total_lines': file_data.get('summary', {}).get('num_statements', 0),
                        'missing_lines': file_data.get('summary', {}).get('missing_lines', 0),
                        'percent': file_data.get('summary', {}).get('percent_covered', 0),
                        'branches_covered': file_data.get('summary', {}).get('covered_branches', 0),
                        'total_branches': file_data.get('summary', {}).get('num_branches', 0),
                        'branch_percent': file_data.get('summary', {}).get('percent_covered_branches', 0)
                    }
        
        return jsonify({
            'status': 'success',
            'summary': summary,
            'timestamp': datetime.fromtimestamp(os.path.getmtime(coverage_file)).isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error reading coverage summary: {str(e)}'
        }), 500


@coverage_bp.route('/html', methods=['GET'])
def view_html_report():
    """
    Serve HTML coverage report
    ---
    tags:
      - Coverage
    responses:
      200:
        description: HTML coverage report
    """
    htmlcov_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'htmlcov')
    
    if not os.path.exists(htmlcov_dir):
        return jsonify({
            'status': 'not_found',
            'message': 'HTML coverage report not found. Run coverage analysis first.',
            'run_url': '/api/coverage/run'
        }), 404
    
    return send_from_directory(htmlcov_dir, 'index.html')


@coverage_bp.route('/html/<path:filename>', methods=['GET'])
def serve_html_report_files(filename):
    """
    Serve HTML coverage report static files
    ---
    tags:
      - Coverage
    parameters:
      - name: filename
        in: path
        type: string
        required: true
    responses:
      200:
        description: Static file
    """
    htmlcov_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'htmlcov')
    return send_from_directory(htmlcov_dir, filename)


@coverage_bp.route('/report', methods=['GET'])
def get_detailed_report():
    """
    Get detailed coverage report for all files
    ---
    tags:
      - Coverage
    responses:
      200:
        description: Detailed coverage report
    """
    try:
        coverage_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coverage.json')
        
        if not os.path.exists(coverage_file):
            return jsonify({
                'status': 'not_found',
                'message': 'No coverage report found. Run coverage analysis first.',
                'run_url': '/api/coverage/run'
            }), 404
        
        with open(coverage_file, 'r') as f:
            coverage_data = json.load(f)
            
            detailed_report = {
                'totals': coverage_data.get('totals', {}),
                'files': {}
            }
            
            # Extract detailed file information
            files_data = coverage_data.get('files', {})
            for file_path, file_data in files_data.items():
                if file_path.endswith('.py') and not file_path.startswith('tests/'):
                    file_name = os.path.basename(file_path)
                    detailed_report['files'][file_name] = {
                        'summary': file_data.get('summary', {}),
                        'missing_lines': file_data.get('missing_lines', []),
                        'executed_lines': file_data.get('executed_lines', []),
                        'excluded_lines': file_data.get('excluded_lines', [])
                    }
        
        return jsonify({
            'status': 'success',
            'report': detailed_report,
            'timestamp': datetime.fromtimestamp(os.path.getmtime(coverage_file)).isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error reading detailed report: {str(e)}'
        }), 500


@coverage_bp.route('/badge', methods=['GET'])
def get_coverage_badge():
    """
    Get coverage badge (SVG format)
    ---
    tags:
      - Coverage
    responses:
      200:
        description: SVG badge
    """
    try:
        coverage_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coverage.json')
        
        if not os.path.exists(coverage_file):
            # Return default badge
            badge = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="20">
    <rect width="100" height="20" fill="#555"/>
    <text x="50" y="14" font-family="Arial" font-size="12" fill="#fff" text-anchor="middle">No data</text>
</svg>'''
            return badge, 200, {'Content-Type': 'image/svg+xml'}
        
        with open(coverage_file, 'r') as f:
            coverage_data = json.load(f)
            percent = coverage_data.get('totals', {}).get('percent_covered', 0)
            
            # Determine color based on coverage
            if percent >= 80:
                color = '#4c1'  # Green
            elif percent >= 60:
                color = '#dfb317'  # Yellow
            else:
                color = '#e05d44'  # Red
            
            badge = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="120" height="20">
    <rect width="120" height="20" fill="#555"/>
    <rect x="60" width="60" height="20" fill="{color}"/>
    <text x="30" y="14" font-family="Arial" font-size="12" fill="#fff" text-anchor="middle">coverage</text>
    <text x="90" y="14" font-family="Arial" font-size="12" fill="#fff" text-anchor="middle">{percent:.1f}%</text>
</svg>'''
            
            return badge, 200, {'Content-Type': 'image/svg+xml'}
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error generating badge: {str(e)}'
        }), 500