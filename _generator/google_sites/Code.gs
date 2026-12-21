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
