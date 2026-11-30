import sys, os, types
sys.path.insert(0, ".")

from unittest.mock import MagicMock

# Mock non-standard packages
sys.modules["folium"] = MagicMock()
sys.modules["streamlit_folium"] = MagicMock()
sys.modules["plotly"] = MagicMock()
sys.modules["plotly.graph_objects"] = MagicMock()
sys.modules["plotly.subplots"] = MagicMock()

st_mod = types.ModuleType("streamlit")
comp_mod = types.ModuleType("streamlit.components")
v1_mod = types.ModuleType("streamlit.components.v1")
v1_mod.html = lambda *a, **kw: None
comp_mod.v1 = v1_mod
st_mod.components = comp_mod

sys.modules["streamlit"] = st_mod
sys.modules["streamlit.components"] = comp_mod
sys.modules["streamlit.components.v1"] = v1_mod

radio_calls = []

class MockContainer:
    def __enter__(self): return self
    def __exit__(self, *args): pass

class MockExpander:
    def __init__(self, title, expanded=False):
        self.title = title
    def __enter__(self): return self
    def __exit__(self, *args): pass

st_mod.set_page_config = lambda **kw: None
st_mod.sidebar = MockContainer()
st_mod.container = lambda **kw: MockContainer()
st_mod.expander = lambda title, expanded=False: MockExpander(title, expanded)
st_mod.columns = lambda n, **kw: [MockContainer() for _ in range(n if isinstance(n, int) else len(n))]
st_mod.radio = lambda label, options, **kw: (radio_calls.append(label), options[0])[1]
st_mod.button = lambda label, key=None, disabled=False: False
st_mod.file_uploader = lambda label, **kw: None
st_mod.markdown = lambda *a, **kw: None
st_mod.write = lambda *a, **kw: None
st_mod.toast = lambda *a, **kw: None
st_mod.caption = lambda *a, **kw: None
st_mod.info = lambda *a, **kw: None
st_mod.error = lambda *a, **kw: None
st_mod.progress = lambda *a, **kw: MagicMock()
st_mod.plotly_chart = lambda *a, **kw: None
st_mod.dataframe = lambda *a, **kw: None
st_mod.session_state = MagicMock()
st_mod.session_state.page = "landing"

import app

# Test 1: User sidebar radio calls
radio_calls.clear()
app.st.session_state.role = "User"
app.user_page()
print("User page radio calls:", radio_calls)
assert "Destinasi Wisata" not in radio_calls, "Destinasi Wisata radio button still in user page!"

# Test 2: Admin sidebar radio calls
radio_calls.clear()
app.st.session_state.role = "Admin"
app.admin_page()
print("Admin page radio calls:", radio_calls)
assert "Destinasi Wisata" not in radio_calls, "Destinasi Wisata radio button still in admin page!"
assert "Metode Peramalan" in radio_calls, "Metode Peramalan radio button missing in admin page!"

print("\nUI radio verification passed: 'Destinasi Wisata' dropdown/radio is completely removed from both User & Admin!")
