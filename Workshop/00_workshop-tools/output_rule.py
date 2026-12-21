"""The output rule, written once here and carried by every checklist file of the kit; the schemas hold it as a fixed text."""
OUTPUT_RULE = ("Every record written for this checklist is a JSON file (UTF-8) that starts with the header fields of tools/master-files/record.schema.json. "
               "A record named without a file type is a .json file. Markdown is only for platform files: README, CHANGELOG, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT, SUPPORT, GOVERNANCE, MAINTAINERS, "
               "the agent rule files and the pull request template. A diagram keeps the format of its recorded tool, and a file whose tool fixes the format keeps it. People read a page built from the JSON.")
RULE_SCHEMA = {"description": "Fixed text: which format the project writes its records in.", "const": OUTPUT_RULE}
# evidence that names a Markdown record is refused; platform files are allowed
EVIDENCE = r"^(?!.*(?<![\w.-])(?!(?:README|CHANGELOG|CONTRIBUTING|SECURITY|CODE_OF_CONDUCT|SUPPORT|GOVERNANCE|MAINTAINERS|AGENTS|CLAUDE|GEMINI|pull_request_template)\.md)[\w.\[\]-]+\.md(?![\w])).*$"
