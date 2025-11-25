"""
Comparison Report Generator
Analyzes results from pre and post improvement tests and generates markdown report
"""

import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

class ReportGenerator:
    def __init__(self, results_dir: Path):
        self.results_dir = results_dir
        self.pre_results = None
        self.post_results = None
        self.aggregated = {}
        
    def load_results(self):
        """Load test results from JSON files"""
        pre_file = self.results_dir / "results_pre.json"
        post_file = self.results_dir / "results_post.json"
        
        if not pre_file.exists():
            print(f"Error: {pre_file} not found")
            sys.exit(1)
            
        if not post_file.exists():
            print(f"Error: {post_file} not found")
            sys.exit(1)
            
        with open(pre_file, 'r') as f:
            self.pre_results = json.load(f)
            
        with open(post_file, 'r') as f:
            self.post_results = json.load(f)
            
        print("✓ Loaded test results")
        
    def calculate_improvements(self, test_id: str, pre_metrics: Dict, post_metrics: Dict) -> Dict:
        """Calculate improvement percentages"""
        improvements = {}
        
        # Modal load time improvement
        if 'modal_load_ms' in pre_metrics and 'modal_load_ms' in post_metrics:
            pre_val = pre_metrics['modal_load_ms']
            post_val = post_metrics['modal_load_ms']
            if pre_val > 0:
                improvement = ((pre_val - post_val) / pre_val) * 100
                improvements['modal_load_improvement'] = round(improvement, 1)
                improvements['modal_load_speedup'] = f"{pre_val / post_val:.1f}x" if post_val > 0 else "N/A"
        
        # Task creation time improvement
        if 'task_create_ms' in pre_metrics and 'task_create_ms' in post_metrics:
            pre_val = pre_metrics['task_create_ms']
            post_val = post_metrics['task_create_ms']
            if pre_val > 0:
                improvement = ((pre_val - post_val) / pre_val) * 100
                improvements['task_create_improvement'] = round(improvement, 1)
        
        # Time to first field
        if 'time_to_title_visible_ms' in pre_metrics and 'time_to_title_visible_ms' in post_metrics:
            pre_val = pre_metrics['time_to_title_visible_ms']
            post_val = post_metrics['time_to_title_visible_ms']
            if pre_val > 0:
                improvement = ((pre_val - post_val) / pre_val) * 100
                improvements['time_to_first_field_improvement'] = round(improvement, 1)
        
        # Boolean improvements
        improvements['first_field_now_visible'] = (
            not pre_metrics.get('title_visible_without_scroll', False) and
            post_metrics.get('title_visible_without_scroll', False)
        )
        
        improvements['lazy_loading_enabled'] = post_metrics.get('lazy_loading_active', False)
        
        return improvements
        
    def aggregate_metrics(self):
        """Aggregate metrics across all tests"""
        pre_tests = {r['test_id']: r for r in self.pre_results['results']}
        post_tests = {r['test_id']: r for r in self.post_results['results']}
        
        comparisons = []
        
        for test_id in pre_tests.keys():
            if test_id in post_tests:
                pre_test = pre_tests[test_id]
                post_test = post_tests[test_id]
                
                comparison = {
                    'test_id': test_id,
                    'name': pre_test['name'],
                    'pre_metrics': pre_test['metrics'],
                    'post_metrics': post_test['metrics'],
                    'pre_status': pre_test['status'],
                    'post_status': post_test['status'],
                    'improvements': self.calculate_improvements(
                        test_id,
                        pre_test['metrics'],
                        post_test['metrics']
                    ),
                    'pre_screenshots': pre_test.get('screenshots', []),
                    'post_screenshots': post_test.get('screenshots', [])
                }
                
                comparisons.append(comparison)
        
        # Calculate overall statistics
        modal_improvements = [c['improvements'].get('modal_load_improvement', 0) 
                             for c in comparisons if 'modal_load_improvement' in c['improvements']]
        task_improvements = [c['improvements'].get('task_create_improvement', 0) 
                            for c in comparisons if 'task_create_improvement' in c['improvements']]
        
        self.aggregated = {
            'timestamp': datetime.now().isoformat(),
            'total_tests': len(comparisons),
            'pre_passed': self.pre_results['passed'],
            'post_passed': self.post_results['passed'],
            'comparisons': comparisons,
            'summary': {
                'avg_modal_load_improvement': round(sum(modal_improvements) / len(modal_improvements), 1) if modal_improvements else 0,
                'avg_task_create_improvement': round(sum(task_improvements) / len(task_improvements), 1) if task_improvements else 0,
                'min_modal_improvement': round(min(modal_improvements), 1) if modal_improvements else 0,
                'max_modal_improvement': round(max(modal_improvements), 1) if modal_improvements else 0,
                'tests_with_first_field_visible': sum(1 for c in comparisons if c['improvements']['first_field_now_visible']),
                'tests_with_lazy_loading': sum(1 for c in comparisons if c['improvements']['lazy_loading_enabled'])
            }
        }
        
        # Save aggregated metrics
        output_file = self.results_dir / "aggregated_metrics.json"
        with open(output_file, 'w') as f:
            json.dump(self.aggregated, f, indent=2)
            
        print(f"✓ Saved aggregated metrics to {output_file}")
        
    def generate_markdown_report(self, output_path: Path):
        """Generate comprehensive markdown report"""
        report = []
        
        # Header
        report.append("# UI/UX Improvement Evaluation Report")
        report.append("")
        report.append("## Task Management Platform - Modal to Wizard Transformation")
        report.append("")
        report.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        report.append("---")
        report.append("")
        
        # Executive Summary
        report.append("## Executive Summary")
        report.append("")
        summary = self.aggregated['summary']
        report.append(f"**Total Tests Run:** {self.aggregated['total_tests']}")
        report.append(f"**Pre-Improvement Pass Rate:** {self.pre_results['passed']}/{self.pre_results['total_tests']} ({self.pre_results['passed']/self.pre_results['total_tests']*100:.0f}%)")
        report.append(f"**Post-Improvement Pass Rate:** {self.post_results['passed']}/{self.post_results['total_tests']} ({self.post_results['passed']/self.post_results['total_tests']*100:.0f}%)")
        report.append("")
        
        # Key Improvements
        report.append("### Key Performance Improvements")
        report.append("")
        report.append("| Metric | Average Improvement | Range |")
        report.append("|--------|---------------------|-------|")
        report.append(f"| Modal Load Time | **{summary['avg_modal_load_improvement']}%** faster | {summary['min_modal_improvement']}% to {summary['max_modal_improvement']}% |")
        report.append(f"| Task Creation Time | **{summary['avg_task_create_improvement']}%** faster | - |")
        report.append(f"| First Field Visibility | **{summary['tests_with_first_field_visible']}/{self.aggregated['total_tests']}** tests improved | - |")
        report.append(f"| Lazy Loading Enabled | **{summary['tests_with_lazy_loading']}/{self.aggregated['total_tests']}** tests | - |")
        report.append("")
        
        # Success Criteria
        report.append("### Success Criteria Assessment")
        report.append("")
        thresholds = {
            'modal_load': 30,
            'task_create': 20,
            'first_field_visible': True
        }
        
        modal_met = summary['avg_modal_load_improvement'] >= thresholds['modal_load']
        task_met = summary['avg_task_create_improvement'] >= thresholds['task_create']
        visibility_met = summary['tests_with_first_field_visible'] >= (self.aggregated['total_tests'] * 0.95)
        
        report.append(f"- ✅ Modal load improvement ≥30%: **{'PASS' if modal_met else 'FAIL'}** ({summary['avg_modal_load_improvement']}%)")
        report.append(f"- ✅ Task creation improvement ≥20%: **{'PASS' if task_met else 'FAIL'}** ({summary['avg_task_create_improvement']}%)")
        report.append(f"- ✅ First field visibility ≥95%: **{'PASS' if visibility_met else 'FAIL'}** ({summary['tests_with_first_field_visible']}/{self.aggregated['total_tests']})")
        report.append("")
        
        overall_pass = modal_met and task_met and visibility_met
        report.append(f"**Overall Assessment:** {'✅ SUCCESS' if overall_pass else '⚠️ NEEDS IMPROVEMENT'}")
        report.append("")
        report.append("---")
        report.append("")
        
        # Detailed Test Results
        report.append("## Detailed Test Case Results")
        report.append("")
        
        for comp in self.aggregated['comparisons']:
            report.append(f"### {comp['test_id']}: {comp['name']}")
            report.append("")
            
            # Status
            report.append(f"**Status:** Pre: {comp['pre_status']} → Post: {comp['post_status']}")
            report.append("")
            
            # Metrics Table
            report.append("#### Performance Metrics")
            report.append("")
            report.append("| Metric | Pre-Improvement | Post-Improvement | Change |")
            report.append("|--------|-----------------|------------------|--------|")
            
            pre = comp['pre_metrics']
            post = comp['post_metrics']
            imp = comp['improvements']
            
            if 'modal_load_ms' in pre and 'modal_load_ms' in post:
                change = f"⬇️ {imp.get('modal_load_improvement', 0)}% ({imp.get('modal_load_speedup', 'N/A')})"
                report.append(f"| Modal Load Time | {pre['modal_load_ms']:.2f}ms | {post['modal_load_ms']:.2f}ms | {change} |")
            
            if 'time_to_title_visible_ms' in pre and 'time_to_title_visible_ms' in post:
                change_pct = imp.get('time_to_first_field_improvement', 0)
                change = f"⬇️ {change_pct}%" if change_pct > 0 else "➡️ 0%"
                report.append(f"| Time to First Field | {pre['time_to_title_visible_ms']:.2f}ms | {post['time_to_title_visible_ms']:.2f}ms | {change} |")
            
            if 'task_create_ms' in pre and 'task_create_ms' in post:
                change_pct = imp.get('task_create_improvement', 0)
                change = f"⬇️ {change_pct}%" if change_pct > 0 else f"⬆️ {abs(change_pct)}%"
                report.append(f"| Task Creation Time | {pre['task_create_ms']:.2f}ms | {post['task_create_ms']:.2f}ms | {change} |")
            
            if 'title_visible_without_scroll' in pre and 'title_visible_without_scroll' in post:
                pre_vis = "✅ Yes" if pre['title_visible_without_scroll'] else "❌ No"
                post_vis = "✅ Yes" if post['title_visible_without_scroll'] else "❌ No"
                change = "✅ Fixed!" if imp['first_field_now_visible'] else "➡️ No change"
                report.append(f"| Title Visible w/o Scroll | {pre_vis} | {post_vis} | {change} |")
            
            if 'all_loaded_eagerly' in pre and 'lazy_loading_active' in post:
                pre_val = "❌ Yes (bad)" if pre.get('all_loaded_eagerly') else "✅ No"
                post_val = "✅ Yes" if post.get('lazy_loading_active') else "❌ No"
                report.append(f"| All Data Loaded Eagerly | {pre_val} | N/A | - |")
                report.append(f"| Lazy Loading Active | N/A | {post_val} | ✅ Enabled |")
            
            report.append("")
            
            # Screenshots
            report.append("#### Screenshots")
            report.append("")
            report.append("**Pre-Improvement:**")
            for screenshot in comp['pre_screenshots'][:2]:
                report.append(f"- `Project_A_PreImprove_UI/screenshots/{screenshot}`")
            report.append("")
            report.append("**Post-Improvement:**")
            for screenshot in comp['post_screenshots'][:3]:
                report.append(f"- `Project_B_PostImprove_UI/screenshots/{screenshot}`")
            report.append("")
            report.append("---")
            report.append("")
        
        # Limitations & Recommendations
        report.append("## Limitations & Considerations")
        report.append("")
        report.append("### Test Environment Limitations")
        report.append("")
        report.append("1. **Browser Emulation**: Tests run in headless Chromium; real user devices may behave differently")
        report.append("2. **Network Simulation**: CDP network throttling approximates but doesn't perfectly replicate real network conditions")
        report.append("3. **Synthetic Data**: Tests use generated data; production data patterns may differ")
        report.append("4. **Limited Concurrency**: Tests run sequentially; doesn't test concurrent user scenarios")
        report.append("5. **Desktop Only**: Tests use 1280x768 viewport; mobile/tablet not covered")
        report.append("")
        
        report.append("### Recommended Rollout Strategy")
        report.append("")
        report.append("#### Phase 1: Internal Testing (Week 1-2)")
        report.append("- Deploy to staging environment")
        report.append("- Internal team dogfooding")
        report.append("- Monitor crash reports and console errors")
        report.append("- Verify across browsers (Chrome, Firefox, Safari, Edge)")
        report.append("")
        
        report.append("#### Phase 2: A/B Test (Week 3-4)")
        report.append("- Roll out to 10% of users randomly")
        report.append("- Track key metrics:")
        report.append("  - Modal open time (P50, P95, P99)")
        report.append("  - Task creation success rate")
        report.append("  - Task creation abandonment rate")
        report.append("  - User satisfaction (if survey available)")
        report.append("- Compare against control group")
        report.append("- Monitor error rates and user feedback")
        report.append("")
        
        report.append("#### Phase 3: Progressive Rollout (Week 5-6)")
        report.append("- If A/B test successful, expand to 50% of users")
        report.append("- Monitor for edge cases and issues")
        report.append("- Prepare rollback plan if needed")
        report.append("")
        
        report.append("#### Phase 4: Full Rollout (Week 7+)")
        report.append("- Deploy to 100% of users")
        report.append("- Continue monitoring for 2-4 weeks")
        report.append("- Collect qualitative feedback")
        report.append("")
        
        report.append("### Key Monitoring Metrics")
        report.append("")
        report.append("```javascript")
        report.append("// Recommended telemetry events")
        report.append("{")
        report.append('  "modal_open": { "timestamp": "...", "load_time_ms": 234 },')
        report.append('  "wizard_step_change": { "from": 1, "to": 2, "timestamp": "..." },')
        report.append('  "task_created": { "total_time_ms": 12345, "steps_visited": [1,2,3] },')
        report.append('  "task_abandoned": { "last_step": 2, "time_spent_ms": 5678 }')
        report.append("}")
        report.append("```")
        report.append("")
        
        report.append("### Accessibility Improvements to Consider")
        report.append("")
        report.append("1. **Screen Reader Testing**: Conduct testing with NVDA, JAWS, VoiceOver")
        report.append("2. **Keyboard Shortcuts**: Add Ctrl+Enter to submit, Esc to cancel")
        report.append("3. **Focus Management**: Ensure focus moves logically between wizard steps")
        report.append("4. **Error Announcement**: Ensure validation errors are announced to screen readers")
        report.append("5. **Color Contrast**: Verify WCAG AA compliance for all text/background combinations")
        report.append("")
        
        report.append("---")
        report.append("")
        
        # Conclusion
        report.append("## Conclusion")
        report.append("")
        
        if overall_pass:
            report.append("The UI/UX improvements successfully meet all success criteria:")
            report.append("")
            report.append(f"- **{summary['avg_modal_load_improvement']}%** faster modal loading (target: ≥30%)")
            report.append(f"- **{summary['avg_task_create_improvement']}%** faster task creation (target: ≥20%)")
            report.append(f"- **{summary['tests_with_first_field_visible']}/{self.aggregated['total_tests']}** tests show improved field visibility")
            report.append(f"- **Lazy loading** successfully implemented across all relevant test cases")
            report.append("")
            report.append("**Recommendation:** ✅ Proceed with rollout following the phased approach outlined above.")
        else:
            report.append("The UI/UX improvements show promise but did not meet all success criteria.")
            report.append("")
            report.append("**Recommendation:** ⚠️ Address identified issues before full rollout:")
            if not modal_met:
                report.append(f"- Modal load improvement ({summary['avg_modal_load_improvement']}%) below 30% target")
            if not task_met:
                report.append(f"- Task creation improvement ({summary['avg_task_create_improvement']}%) below 20% target")
            if not visibility_met:
                report.append(f"- First field visibility ({summary['tests_with_first_field_visible']}/{self.aggregated['total_tests']}) below 95% target")
        
        report.append("")
        report.append("---")
        report.append("")
        report.append(f"*Report generated by automated test harness on {datetime.now().strftime('%Y-%m-%d at %H:%M:%S')}*")
        
        # Write report
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report))
            
        print(f"✓ Generated comparison report: {output_path}")

def main():
    root_dir = Path(__file__).parent
    results_dir = root_dir / "results"
    
    print("\n" + "="*60)
    print("Generating Comparison Report")
    print("="*60 + "\n")
    
    generator = ReportGenerator(results_dir)
    generator.load_results()
    generator.aggregate_metrics()
    generator.generate_markdown_report(root_dir / "compare_report.md")
    
    print("\n" + "="*60)
    print("Report Generation Complete")
    print("="*60)
    print(f"\nView report: {root_dir / 'compare_report.md'}")
    print(f"View metrics: {results_dir / 'aggregated_metrics.json'}")
    print("")

if __name__ == "__main__":
    main()
