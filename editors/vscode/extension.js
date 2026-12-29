const vscode = require("vscode");
const { program, mistakes } = require("./check.js");

exports.activate = (context) => {
  const found = vscode.languages.createDiagnosticCollection("eagle");
  const waiting = new Map();
  let told = false;

  async function check(doc) {
    if (doc.languageId !== "eagle-law" || !vscode.workspace.isTrusted) return;
    const folder = vscode.workspace.getWorkspaceFolder(doc.uri)?.uri.fsPath;
    const bin = program(vscode.workspace.getConfiguration("eagle").get("program"), folder ? [folder] : []);
    if (!bin) {
      if (!told) vscode.window.showInformationMessage("The eagle program was not found, so .law files are not checked. Install it, or set eagle.program.");
      told = true;
      return;
    }
    const version = doc.version;
    // the open folder holds the sources that are quoted, if it has some
    const own = folder && (await vscode.workspace.findFiles(new vscode.RelativePattern(folder, "law/**/*.law"), null, 1)).length ? folder : undefined;
    try {
      const list = await mistakes(bin, own, doc.getText());
      if (doc.version !== version) return;
      found.set(doc.uri, list.map((m) => Object.assign(new vscode.Diagnostic(doc.validateRange(new vscode.Range(doc.positionAt(doc.offsetAt(new vscode.Position(m.line, m.column))), doc.positionAt(doc.offsetAt(new vscode.Position(m.line, m.column)) + m.length))), m.message, m.error ? vscode.DiagnosticSeverity.Error : vscode.DiagnosticSeverity.Warning), { source: "eagle" })));
    } catch (e) {
      found.set(doc.uri, [new vscode.Diagnostic(new vscode.Range(0, 0, 0, 1), `not checked: ${e.message}`, vscode.DiagnosticSeverity.Warning)]);
    }
  }

  const soon = (doc) => {
    clearTimeout(waiting.get(doc.uri.toString()));
    waiting.set(doc.uri.toString(), setTimeout(() => check(doc), 400));
  };
  context.subscriptions.push(
    found,
    vscode.workspace.onDidOpenTextDocument(check),
    vscode.workspace.onDidChangeTextDocument((e) => soon(e.document)),
    vscode.workspace.onDidCloseTextDocument((d) => found.delete(d.uri)),
    vscode.workspace.onDidGrantWorkspaceTrust(() => vscode.workspace.textDocuments.forEach(check)),
  );
  vscode.workspace.textDocuments.forEach(check);
};
