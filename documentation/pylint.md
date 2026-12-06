torso@TorsOmen:~/ohjelmat/sovellus$ pylint *.py
************* Module SQl_searches
SQl_searches.py:24:12: C0303: Trailing whitespace (trailing-whitespace)
SQl_searches.py:217:0: C0304: Final newline missing (missing-final-newline)
SQl_searches.py:1:0: C0114: Missing module docstring (missing-module-docstring)
SQl_searches.py:1:0: C0103: Module name "SQl_searches" doesn't conform to snake_case naming style (invalid-name)
SQl_searches.py:26:0: C0116: Missing function or method docstring (missing-function-docstring)
SQl_searches.py:31:0: C0116: Missing function or method docstring (missing-function-docstring)
SQl_searches.py:55:0: C0116: Missing function or method docstring (missing-function-docstring)
SQl_searches.py:62:0: C0116: Missing function or method docstring (missing-function-docstring)
SQl_searches.py:69:0: C0116: Missing function or method docstring (missing-function-docstring)
SQl_searches.py:75:0: C0116: Missing function or method docstring (missing-function-docstring)
SQl_searches.py:98:0: C0116: Missing function or method docstring (missing-function-docstring)
SQl_searches.py:98:0: R0913: Too many arguments (7/5) (too-many-arguments)
SQl_searches.py:98:0: R0917: Too many positional arguments (7/5) (too-many-positional-arguments)
SQl_searches.py:147:0: C0116: Missing function or method docstring (missing-function-docstring)
SQl_searches.py:147:0: R0913: Too many arguments (7/5) (too-many-arguments)
SQl_searches.py:147:0: R0917: Too many positional arguments (7/5) (too-many-positional-arguments)
************* Module app
app.py:127:17: C0303: Trailing whitespace (trailing-whitespace)
app.py:175:50: C0303: Trailing whitespace (trailing-whitespace)
app.py:297:0: C0304: Final newline missing (missing-final-newline)
app.py:56:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:7:0: C0411: standard import "functools.wraps" should be placed before third party imports "flask.Flask", "flask.redirect" (wrong-import-order)
app.py:8:0: C0411: standard import "hmac.compare_digest" should be placed before third party imports "flask.Flask", "flask.redirect" (wrong-import-order)
************* Module config
config.py:1:0: C0304: Final newline missing (missing-final-newline)
config.py:1:0: C0114: Missing module docstring (missing-module-docstring)
config.py:1:0: C0103: Constant name "secret_key" doesn't conform to UPPER_CASE naming style (invalid-name)
************* Module db
db.py:1:0: C0114: Missing module docstring (missing-module-docstring)
db.py:4:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:10:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:10:0: W0102: Dangerous default value [] as argument (dangerous-default-value)
db.py:20:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:23:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:23:0: W0102: Dangerous default value [] as argument (dangerous-default-value)
************* Module validation
validation.py:34:0: C0116: Missing function or method docstring (missing-function-docstring)

-----------------------------------
Your code has been rated at 8.99/10 (29.11.2026)