import streamlit as st
import ast, re, math
from collections import Counter
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title='Advanced AI Code Reviewer', layout='wide')
st.title('Advanced AI Code Reviewer')

code = st.text_area('Paste Python Code', height=320)

class Analyzer(ast.NodeVisitor):
    def __init__(self):
        self.imports=[]; self.used=set(); self.assigned=[]; self.funcs=0; self.branches=1
    def visit_Import(self,node):
        for n in node.names: self.imports.append(n.asname or n.name.split('.')[0])
        self.generic_visit(node)
    def visit_ImportFrom(self,node):
        for n in node.names: self.imports.append(n.asname or n.name)
        self.generic_visit(node)
    def visit_Name(self,node):
        if isinstance(node.ctx, ast.Load): self.used.add(node.id)
        if isinstance(node.ctx, ast.Store): self.assigned.append(node.id)
    def visit_FunctionDef(self,node): self.funcs +=1; self.generic_visit(node)
    def visit_If(self,node): self.branches +=1; self.generic_visit(node)
    def visit_For(self,node): self.branches +=1; self.generic_visit(node)
    def visit_While(self,node): self.branches +=1; self.generic_visit(node)
    def visit_Try(self,node): self.branches +=1; self.generic_visit(node)

def security_scan(src):
    issues=[]
    pats={r'eval\\(':'Avoid eval()', r'exec\\(':'Avoid exec()', r'password\\s*=':'Hardcoded password suspected', r'subprocess\\.Popen':'Check command injection risk'}
    for p,msg in pats.items():
        if re.search(p,src): issues.append(msg)
    return issues

def ai_bug_hints(src):
    hints=[]
    if 'range(len(' in src: hints.append('Consider direct iteration instead of range(len(...)).')
    if src.count('print(') > 5: hints.append('Too many print statements; use logging.')
    if '==' in src and 'None' in src: hints.append('Use is / is not when comparing with None.')
    return hints

if st.button('Analyze'):
    if not code.strip(): st.warning('Paste code first'); st.stop()
    syntax_ok=True
    try:
        tree=ast.parse(code)
    except SyntaxError as e:
        syntax_ok=False
        st.error(f'Syntax Error: line {e.lineno}: {e.msg}')
    if syntax_ok:
        a=Analyzer(); a.visit(tree)
        unused_imports=[x for x in a.imports if x not in a.used]
        assigned=[x for x in a.assigned if not x.startswith('_')]
        unused_vars=[x for x,c in Counter(assigned).items() if x not in a.used]
        complexity=min(100, a.branches*10)
        maintain=max(0,100-complexity+10)
        sec=security_scan(code)
        bugs=ai_bug_hints(code)

        c1,c2=st.columns(2)
        with c1:
            st.subheader('Findings')
            st.write('Unused Imports:', unused_imports or 'None')
            st.write('Unused Variables:', unused_vars or 'None')
            st.write('Functions:', a.funcs)
            st.write('Complexity Score:', complexity)
        with c2:
            st.subheader('Security Issues')
            if sec:
                for i in sec: st.warning(i)
            else: st.success('No obvious security issues found')
            st.subheader('AI Bug Hints')
            if bugs:
                for b in bugs: st.info(b)
            else: st.success('No common bug patterns found')

        st.subheader('Quality Dashboard')
        df=pd.DataFrame({'Metric':['Complexity','Maintainability','Security'], 'Score':[complexity, maintain, max(0,100-len(sec)*25)]})
        st.bar_chart(df.set_index('Metric'))
