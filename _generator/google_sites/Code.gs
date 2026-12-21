/**
 * VA Division A Science Olympiad 2026-27 — builds the native Google pieces for the Google Site:
 *   • a Drive folder with every study-slide PDF (viewable by anyone with the link)
 *   • one auto-graded Google Forms quiz per event (25 questions, answer key, instant score)
 * Run buildAll(). It is safe to re-run: existing files with the same name are reused.
 * Links are logged and saved to "links.json" in the folder.
 */
var RAW = 'https://raw.githubusercontent.com/science-portal/vaso2026/main/';
var FOLDER = 'VA Division A Science Olympiad 2026-27';

function buildAll() {
  var data = JSON.parse(UrlFetchApp.fetch(RAW + '_generator/google_sites/quizzes.json').getContentText());
  var root = getFolder_(DriveApp.getRootFolder(), FOLDER);
  var slidesDir = getFolder_(root, 'Study Slides');
  var quizDir = getFolder_(root, 'Practice Tests');
  var links = {};
  data.forEach(function (ev) {
    links[ev.slug] = { name: ev.name, slides: slidesPdf_(ev, slidesDir), quiz: quiz_(ev, quizDir) };
    Logger.log(ev.slug + ' ✓');
  });
  var json = JSON.stringify(links, null, 1);
  var old = root.getFilesByName('links.json');
  while (old.hasNext()) old.next().setTrashed(true);
  root.createFile('links.json', json, 'application/json');
  Logger.log('LINKS ' + json);
  Logger.log('FOLDER ' + root.getUrl());
}

function getFolder_(parent, name) {
  var it = parent.getFoldersByName(name);
  return it.hasNext() ? it.next() : parent.createFolder(name);
}

function slidesPdf_(ev, dir) {
  var fname = ev.slides.split('/').pop();
  var it = dir.getFilesByName(fname);
  var file = it.hasNext() ? it.next() : dir.createFile(UrlFetchApp.fetch(RAW + ev.slides).getBlob().setName(fname));
  file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
  return { id: file.getId(), url: 'https://drive.google.com/file/d/' + file.getId() + '/view' };
}

function quiz_(ev, dir) {
  var title = ev.name + ' — Practice Test (2026-27)';
  var it = dir.getFilesByName(title);
  var form;
  if (it.hasNext()) {
    form = FormApp.openById(it.next().getId());
    if (form.getItems().length === ev.questions.length + 4) return links_(form); // already complete
    form.getItems().forEach(function (i) { form.deleteItem(i); });
  } else {
    form = FormApp.create(title);
    DriveApp.getFileById(form.getId()).moveTo(dir);
  }
  form.setTitle(title)
    .setDescription('VA Division A Science Olympiad · ' + (ev.kind === 'build' ? 'Build' : 'Written') + ' Event\n' +
      ev.questions.length + ' questions, 1 point each. Submit to see your score and the correct answers right away.\n' +
      'Original practice questions based on the 2026-2027 VA Division A Rules Manual — not an official VASO test.')
    .setIsQuiz(true)
    .setCollectEmail(false)
    .setAllowResponseEdits(false)
    .setLimitOneResponsePerUser(false)
    .setShowLinkToRespondAgain(true)
    .setProgressBar(true)
    .setConfirmationMessage('Nice work! Click "View score" to see what you got right, then review the study guide and try again.');
  try { form.setPublishingSummary(false); } catch (e) {}
  form.addTextItem().setTitle('Your name (optional)');
  var parts = { mc: 'Part 1 — Multiple Choice', tf: 'Part 2 — True or False', fill: 'Part 3 — Complete the Sentence' };
  var last = null;
  ev.questions.forEach(function (q, n) {
    if (q.type !== last) { form.addSectionHeaderItem().setTitle(parts[q.type]); last = q.type; }
    var item = form.addMultipleChoiceItem();
    item.setTitle((n + 1) + '. ' + q.q).setPoints(1).setRequired(false);
    item.setChoices(q.choices.map(function (c, i) { return item.createChoice(c, i === q.answer); }));
  });
  try { if (form.setPublished) form.setPublished(true); } catch (e) {}
  form.setAcceptingResponses(true);
  return links_(form);
}

function links_(form) {
  return { id: form.getId(), url: form.getPublishedUrl(), edit: form.getEditUrl() };
}

/* ───────────── Google Slides + Google Docs study materials ─────────────
 * buildGoogleFiles(): converts the PowerPoint decks and Word study guides in
 * _generator/google_sites/office/ into native Google Slides / Google Docs inside
 *   VA Division A Science Olympiad 2026-27 / Study Slides  and  / Study Guides
 * shares them view-only with anyone who has the link (quizzes are NOT shared),
 * moves the Google Site and this script into the same folder, and logs
 *   G|slug|slidesId|docId   (and G|coaches||docId)
 * Re-runnable: files that already exist are reused (it stops safely near the 6-minute limit).
 */
var SITE_FILE_ID = '1E3vNzlN7-mPXQMhfhPgnkY_xfL2P0xmy';
var GSLIDES = 'application/vnd.google-apps.presentation';
var GDOCS = 'application/vnd.google-apps.document';
var PPTX = 'application/vnd.openxmlformats-officedocument.presentationml.presentation';
var DOCX = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document';

function buildGoogleFiles() {
  var t0 = Date.now();
  var data = JSON.parse(UrlFetchApp.fetch(RAW + '_generator/google_sites/quizzes.json').getContentText());
  var root = getFolder_(DriveApp.getRootFolder(), FOLDER);
  var slidesDir = getFolder_(root, 'Study Slides');
  var guideDir = getFolder_(root, 'Study Guides');
  // keep the earlier PDF copies, but out of the way
  var pdfDir = getFolder_(slidesDir, 'PDF copies');
  var pdfs = slidesDir.getFilesByType(MimeType.PDF);
  while (pdfs.hasNext()) pdfs.next().moveTo(pdfDir);

  var out = [];
  for (var i = 0; i < data.length; i++) {
    if (Date.now() - t0 > 300000) { Logger.log('TIME — run buildGoogleFiles() again to finish'); return; }
    var ev = data[i];
    var base = ev.slides.split('/').pop().replace('_StudySlides.pdf', '');
    var s = convert_(base + '_StudySlides.pptx', PPTX, GSLIDES, ev.name + ' — Study Slides 2026-27', slidesDir);
    var d = convert_(base + '_StudyGuide.docx', DOCX, GDOCS, ev.name + ' — Study Guide 2026-27', guideDir);
    out.push('G|' + ev.slug + '|' + s + '|' + d);
  }
  var c = convert_('Coaches_and_Families_Guide.docx', DOCX, GDOCS, 'Coaches & Families Guide 2026-27', root);
  out.push('G|coaches||' + c);

  // group everything in one folder
  [SITE_FILE_ID, ScriptApp.getScriptId()].forEach(function (id) {
    try { DriveApp.getFileById(id).moveTo(root); Logger.log('moved ' + id); } catch (e) { Logger.log('MOVE FAILED ' + id + ' ' + e); }
  });
  out.forEach(function (l) { Logger.log(l); });
  Logger.log('FOLDER ' + root.getUrl());
}

function convert_(src, srcMime, target, name, dir) {
  var it = dir.getFilesByName(name);
  var file;
  if (it.hasNext()) {
    file = it.next();
  } else {
    var blob = UrlFetchApp.fetch(RAW + '_generator/google_sites/office/' + src).getBlob();
    var b = 'vaso' + Date.now();
    var meta = JSON.stringify({ name: name, mimeType: target, parents: [dir.getId()] });
    var head = Utilities.newBlob('--' + b + '\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n' + meta +
      '\r\n--' + b + '\r\nContent-Type: ' + srcMime + '\r\n\r\n').getBytes();
    var tail = Utilities.newBlob('\r\n--' + b + '--').getBytes();
    var res = UrlFetchApp.fetch('https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id', {
      method: 'post', contentType: 'multipart/related; boundary=' + b,
      payload: head.concat(blob.getBytes()).concat(tail),
      headers: { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() }, muteHttpExceptions: true,
    });
    if (res.getResponseCode() !== 200) throw new Error(src + ': ' + res.getContentText());
    file = DriveApp.getFileById(JSON.parse(res.getContentText()).id);
  }
  file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
  return file.getId();
}

/** verifyAll(): checks every Slides/Doc is shared view-only by link and sits in the folder, every quiz Form is
 *  NOT shared, accepts responses, and lives in the folder; and that the Site and this script are in the folder. */
function verifyAll() {
  var root = getFolder_(DriveApp.getRootFolder(), FOLDER);
  var inRoot = function (f) { var p = f.getParents(); while (p.hasNext()) { var x = p.next(); if (x.getId() === root.getId()) return true; var q = x.getParents(); while (q.hasNext()) if (q.next().getId() === root.getId()) return true; } return false; };
  var bad = [], n = 0;
  var lines = UrlFetchApp.fetch(RAW + '_generator/google_sites/gfiles.txt').getContentText().trim().split('\n');
  lines.forEach(function (l) {
    l.split('|').slice(1).filter(String).forEach(function (id) {
      var f = DriveApp.getFileById(id); n++;
      if (f.getSharingAccess() !== DriveApp.Access.ANYONE_WITH_LINK || f.getSharingPermission() !== DriveApp.Permission.VIEW) bad.push('sharing ' + f.getName());
      if (!inRoot(f)) bad.push('folder ' + f.getName());
    });
  });
  var forms = getFolder_(root, 'Practice Tests').getFiles(), nf = 0;
  while (forms.hasNext()) {
    var ff = forms.next(); nf++;
    if (ff.getSharingAccess() !== DriveApp.Access.PRIVATE) bad.push('form shared ' + ff.getName());
    var fm = FormApp.openById(ff.getId());
    if (!fm.isAcceptingResponses() || !fm.isQuiz()) bad.push('form closed ' + ff.getName());
  }
  [SITE_FILE_ID, ScriptApp.getScriptId()].forEach(function (id) { if (!inRoot(DriveApp.getFileById(id))) bad.push('not in folder ' + id); });
  Logger.log('VERIFY files=' + n + ' forms=' + nf + ' problems=' + bad.length + ' ' + bad.join('; '));
}
