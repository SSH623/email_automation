// Tests for the subject line and preheader options in Email_Studio_Sandbox.html.
// The app is a single HTML file, so the functions under test are read out of it by name and run
// here. Run with: node --test "Workfront/Email Studio/tests/"
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const html = readFileSync(fileURLToPath(new URL('../Email_Studio_Sandbox.html', import.meta.url)), 'utf8');

function source(name) {
  const start = html.indexOf('    function ' + name + '(');
  assert.notEqual(start, -1, name + ' not found');
  const end = html.indexOf('\n    }\n', start) + 6;
  return html.slice(start, end);
}
function constant(name) {
  const start = html.indexOf('    const ' + name + ' =');
  assert.notEqual(start, -1, name + ' not found');
  return html.slice(start, html.indexOf('};\n', start) + 3);
}

const names = ['choiceFromRow', 'applyChoice', 'setActiveChoiceText', 'selectChoice', 'choiceForSave',
  'normalizeTypeKey', 'canonicalEmailType', 'eventRowToAppRow', 'minimumSendDate'];
const app = new Function(
  constant('CHOICE_SLOTS') + names.map(source).join('\n') + '\nreturn {' + names.join(',') + '};'
)();

// Loads both fields of a row onto a bare email, as the app does on load.
function load(row) {
  const email = {};
  app.applyChoice(email, 'subject', app.choiceFromRow(row, 'subject'));
  app.applyChoice(email, 'preheader', app.choiceFromRow(row, 'preheader'));
  return email;
}
const buttons = (email, field) => (email[field + 'Options'].length > 1 ? email[field + 'Options'].length : 0);

test('one value: one input, no buttons, saved in _1 with index 1', () => {
  const email = load({ subject_line_1: 'Only subject', preheader_text_1: 'Only preheader' });
  assert.equal(email.subject, 'Only subject');
  assert.equal(buttons(email, 'subject'), 0);
  assert.equal(buttons(email, 'preheader'), 0);
  assert.deepEqual(app.choiceForSave(email, 'subject'), {
    subject_line_1: 'Only subject', subject_line_2: '', subject_line_3: '',
    selected_subject_line: 'Only subject', selected_subject_line_index: '1',
  });
});

test('two values: two buttons, saved index active', () => {
  const email = load({ subject_line_1: 'A', subject_line_2: 'B', selected_subject_line_index: '2' });
  assert.equal(buttons(email, 'subject'), 2);
  assert.equal(email.subjectIndex, 2);
  assert.equal(email.subject, 'B');
});

test('three values: three buttons; editing changes the active option only; switching keeps edits', () => {
  const email = load({ subject_line_1: 'A', subject_line_2: 'B', subject_line_3: 'C', selected_subject_line_index: '1' });
  assert.equal(buttons(email, 'subject'), 3);
  app.setActiveChoiceText(email, 'subject', 'A edited');
  assert.deepEqual(email.subjectOptions, ['A edited', 'B', 'C']);
  app.selectChoice(email, 'subject', 3);
  assert.equal(email.subject, 'C');
  assert.deepEqual(email.subjectOptions, ['A edited', 'B', 'C']);
  app.setActiveChoiceText(email, 'subject', 'C edited');
  assert.deepEqual(email.subjectOptions, ['A edited', 'B', 'C edited']);
  assert.deepEqual(app.choiceForSave(email, 'subject'), {
    subject_line_1: 'A edited', subject_line_2: 'B', subject_line_3: 'C edited',
    selected_subject_line: 'C edited', selected_subject_line_index: '3',
  });
});

test('zero values: one empty input, index 1; typing creates option 1', () => {
  const email = load({});
  assert.equal(email.subject, '');
  assert.equal(email.subjectIndex, 1);
  assert.equal(buttons(email, 'subject'), 0);
  assert.equal(app.choiceForSave(email, 'subject').selected_subject_line_index, '1');
  app.setActiveChoiceText(email, 'subject', 'Typed');
  assert.deepEqual(email.subjectOptions, ['Typed']);
  assert.equal(app.choiceForSave(email, 'subject').subject_line_1, 'Typed');
});

test('missing or out-of-range index defaults to 1', () => {
  assert.equal(load({ subject_line_1: 'A', subject_line_2: 'B' }).subject, 'A');
  assert.equal(load({ subject_line_1: 'A', subject_line_2: 'B', selected_subject_line_index: '0' }).subjectIndex, 1);
  assert.equal(load({ subject_line_1: 'A', subject_line_2: 'B', selected_subject_line_index: '5' }).subjectIndex, 1);
  assert.equal(load({ preheader_text_1: 'P1', preheader_text_2: 'P2' }).preheader, 'P1');
});

test('old payload with single_option is ignored: the data decides', () => {
  const email = load({ single_option: true, subject_line_1: 'A', subject_line_2: 'B', subject_line_3: 'C' });
  assert.equal(buttons(email, 'subject'), 3);
  const single = load({ single_option: false, subject_line_1: 'Only' });
  assert.equal(buttons(single, 'subject'), 0);
  assert.equal('single_option' in app.choiceForSave(email, 'subject'), false);
});

test('confirmation and waitlist always have one value', () => {
  for (const [type, prefix] of [['confirmation', 'CA_'], ['waitlist', 'CW_']]) {
    const row = app.eventRowToAppRow({ [prefix + 'subject_line']: 'S', [prefix + 'preheader_text']: 'P' }, type, null);
    const email = load(row);
    assert.equal(email.subject, 'S');
    assert.equal(email.preheader, 'P');
    assert.equal(buttons(email, 'subject'), 0);
    assert.equal(buttons(email, 'preheader'), 0);
  }
});
