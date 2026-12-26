"""The output rule, written once here and carried by every checklist file of the kit; the schemas hold it as a fixed text."""
OUTPUT_RULE = ("Every record written for this checklist is a JSON file (UTF-8). A document starts with the header fields of tools/workshop-kit/master-files/record.schema.json; a central list holds the fields its own schema in tools/workshop-kit/master-files/ asks for. "
               "In a path, [name] and {name} mean the same: a part the project fills with the real name. "
               "A record named without a file type is a .json file. Markdown is only for platform files: README, CHANGELOG, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT, SUPPORT, GOVERNANCE, MAINTAINERS, "
               "the agent rule files and the pull request template. A diagram keeps the format of its recorded tool, and a file whose tool fixes the format keeps it. People read a page built from the JSON. "
               "Write only the records a checkpoint names. Every other checkpoint is answered inside this file with its status and one line of evidence, 300 characters at most; no extra document is written for it. "
               "Records with a template in tools/workshop-kit/templates/ start as a copy of it. An audit fills 1 audit-result file per step, in at most 2 rounds, and writes no other report.")
RULE_SCHEMA = {"description": "Fixed text: which records the project writes, and in which format.", "const": OUTPUT_RULE}
# evidence that names a Markdown record is refused; platform files are allowed
EVIDENCE = r"^(?!.*(?<![\w.-])(?!(?:README|CHANGELOG|CONTRIBUTING|SECURITY|CODE_OF_CONDUCT|SUPPORT|GOVERNANCE|MAINTAINERS|AGENTS|CLAUDE|GEMINI|pull_request_template)\.md)[\w.\[\]-]+\.md(?![\w])).*$"
MAX_ANSWER = 300  # characters of evidence and of reason
