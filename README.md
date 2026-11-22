# hsl3
Project to separate the source code for the HSL3 sdk from the documentation. This way the source code can be reused as a submodule in logic node development. 

## Generator metadata

Set `HSL3_AUTHOR` and `HSL3_DISCLAIMER` in this directory's `.env` file.
Copy `.env.example` to `.env` if needed. These values are written as comments
in newly generated Python files; existing files are not updated automatically.
Use `\n` inside double-quoted values for multiple lines. If `.env` is absent,
the generator warns and leaves the fields blank. The generator requires
`python-dotenv` to read this file.
