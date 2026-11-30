# hsl3
Project to separate the source code for the HSL3 sdk from the documentation. This way the source code can be reused as a submodule in logic node development. 

## Generator metadata

Set `HSL3_AUTHOR` and `HSL3_DISCLAIMER` in this directory's `.env` file.
Copy `.env.example` to `.env` if needed. These values are written as comments
in newly generated Python files; existing files are not updated automatically.
Use `\n` inside double-quoted values for multiple lines. If `.env` is absent,
the generator warns and leaves the fields blank. The generator requires
`python-dotenv` to read this file.

Generated Python scaffolding includes input handlers and an output identifier
list based on the configuration, along with debug and output helpers. It is
starter code and does not implement node-specific behavior. String values in
the helpers use ISO-8859-1 encoding.

## Store persistence

The local Python framework persists configured stores to `logic-node-stores.json` in the
current working directory. `Hsl3WrapperModule` restores those values before
calling the logic node's `on_init`; `Hsl3Framework.set_store` writes the updated
values back to that file. Generated HSL store records are marked remanent for
the HomeServer runtime.
