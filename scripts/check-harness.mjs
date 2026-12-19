#!/usr/bin/env node
/**
 * 실록셀록(llok) 하네스 검사 스크립트 (zero-dependency, Node.js 20+)
 *
 * 검사 항목 (docs/**\/*.md):
 *   1. 문서 최상단 front matter의 `status:` 값이 draft | confirmed | deprecated 중 하나인지
 *   2. 저장소 상대경로 링크만 사용하는지
 *      - 금지: file:// URI, Windows 드라이브 절대경로, /Users·/home·/root·/mnt, ~/, UNC 경로
 *      - 링크 대상(저장소 루트 기준 `/...` 또는 문서 기준 상대경로)이 실제로 존재하는지
 *   3. 문서 마지막에 9컬럼 작업 이력표가 정확한 헤더와 1개 이상의 행으로 있는지
 *   4. docs/ 하위 모든 폴더에 README_주제.md가 있는지
 *   5. docs/03.개발/06.회고/ 의 회고 문서(README_주제.md, README.md 제외)에 Keep / Problem / Try 절이 있는지
 *   6. docs/ 아래 문서는 최대 2단계 폴더 깊이(docs/NN.분류/MM.하위/파일.md)까지만 있는지 (docs/STATUS.md 제외)
 *
 * 사용법:
 *   node scripts/check-harness.mjs
 *   (오류가 없으면 exit code 0, 오류가 있으면 exit code 1)
 */

import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { dirname, join, posix, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(SCRIPT_DIR, '..');
const DOCS_DIR = join(ROOT, 'docs');

const STATUS_VALUES = new Set(['draft', 'confirmed', 'deprecated']);

const HISTORY_HEADER = [
  '일자',
  '세션',
  '태스크',
  '작업자',
  '작업내용',
  '생성에이전트',
  '모델',
  '참고문서',
  '비고',
];

const errors = [];
let checkedFiles = 0;

function relPath(file) {
  return relative(ROOT, file).split(sep).join('/');
}

function addError(file, lineNo, message) {
  const where = lineNo ? `${relPath(file)}:${lineNo}` : relPath(file);
  errors.push(`  - ${where} — ${message}`);
}

/* ------------------------------------------------------------------ */
/* 파일 수집                                                           */
/* ------------------------------------------------------------------ */

function collectMarkdown(dir) {
  if (!existsSync(dir)) return [];
  const out = [];
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    if (entry.name.startsWith('.')) continue;
    const full = join(dir, entry.name);
    if (entry.isDirectory()) out.push(...collectMarkdown(full));
    else if (entry.isFile() && entry.name.toLowerCase().endsWith('.md')) out.push(full);
  }
  return out.sort();
}

/**
 * 코드 펜스(``` / ~~~)와 인라인 코드(`...`)를 제외한 줄 단위 뷰를 만든다.
 * 인라인 코드는 같은 길이의 공백으로 치환해 줄 번호와 위치를 유지한다.
 */
function stripCode(text) {
  const lines = text.replace(/\r\n/g, '\n').split('\n');
  const out = [];
  let inFence = false;
  let fenceChar = '';
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    const fence = line.match(/^\s*(`{3,}|~{3,})/);
    if (fence) {
      const ch = fence[1][0];
      if (!inFence) {
        inFence = true;
        fenceChar = ch;
        out.push({ line: '', raw: line, code: true, lineNo: i + 1 });
        continue;
      }
      if (ch === fenceChar) {
        inFence = false;
        fenceChar = '';
        out.push({ line: '', raw: line, code: true, lineNo: i + 1 });
        continue;
      }
    }
    if (inFence) {
      out.push({ line: '', raw: line, code: true, lineNo: i + 1 });
      continue;
    }
    const stripped = line.replace(/`[^`]*`/g, (span) => ' '.repeat(span.length));
    out.push({ line: stripped, raw: line, code: false, lineNo: i + 1 });
  }
  return out;
}

/* ------------------------------------------------------------------ */
/* 규칙 1: front matter status                                         */
/* ------------------------------------------------------------------ */

function checkStatus(file, rawLines) {
  if (rawLines.length === 0 || rawLines[0].trim() !== '---') {
    addError(file, 1, '문서 최상단에 front matter(`---`)가 없습니다.');
    return;
  }
  let end = -1;
  for (let i = 1; i < rawLines.length; i++) {
    if (rawLines[i].trim() === '---') {
      end = i;
      break;
    }
  }
  if (end === -1) {
    addError(file, 1, 'front matter가 닫히지 않았습니다(`---`).');
    return;
  }
  const frontMatter = rawLines.slice(1, end);
  const statusLineIndex = frontMatter.findIndex((l) => /^\s*status\s*:/.test(l));
  if (statusLineIndex === -1) {
    addError(file, 2, 'front matter에 `status: draft | confirmed | deprecated` 값이 없습니다.');
    return;
  }
  const value = frontMatter[statusLineIndex]
    .replace(/^\s*status\s*:/, '')
    .replace(/#.*$/, '')
    .trim()
    .replace(/^["']|["']$/g, '');
  if (!STATUS_VALUES.has(value)) {
    addError(
      file,
      statusLineIndex + 2,
      `status 값 "${value}"이(가) 허용값(draft | confirmed | deprecated)이 아닙니다.`,
    );
  }
}

/* ------------------------------------------------------------------ */
/* 규칙 2: 저장소 상대경로 링크                                         */
/* ------------------------------------------------------------------ */

const FORBIDDEN_PATTERNS = [
  { re: /file:\/\//i, label: 'file:// URI' },
  { re: /(^|[\s(`"'\[])[A-Za-z]:[\\/][^\s)`"'\]]*/, label: 'Windows 드라이브 절대경로' },
  { re: /(^|[\s(`"'\[])\/(?:Users|home|root|mnt)\//, label: '로컬 사용자 홈 절대경로' },
  { re: /(^|[\s(`"'\[])\~\//, label: '홈 디렉터리(~/) 경로' },
  { re: /\\\\[A-Za-z0-9_.-]+\\/, label: 'UNC 네트워크 경로' },
];

function isExternalTarget(target) {
  return /^(https?:\/\/|mailto:|tel:|#)/i.test(target) || target.startsWith('//');
}

function checkLinkTarget(file, target, lineNo) {
  let t = target.trim();
  if (t.startsWith('<') && t.endsWith('>')) t = t.slice(1, -1);
  // 제목("...") 제거
  t = t.split(/\s+["'(]/)[0].trim();
  if (!t || isExternalTarget(t)) return;

  if (/^file:/i.test(t)) {
    addError(file, lineNo, `로컬 file:// 링크는 금지입니다: ${target}`);
    return;
  }
  if (/^[A-Za-z]:[\\/]/.test(t) || /^(\/(?:Users|home|root|mnt)\/|~\/)/.test(t)) {
    addError(file, lineNo, `로컬 절대경로 링크는 금지입니다: ${target}`);
    return;
  }

  let pathPart = t.split('#')[0].split('?')[0].trim();
  if (!pathPart) return;
  try {
    pathPart = decodeURIComponent(pathPart);
  } catch {
    // 잘못된 percent-encoding은 그대로 두고 존재 여부만 확인한다.
  }

  if (pathPart.startsWith('/')) {
    const abs = resolve(ROOT, pathPart.slice(1));
    if (abs !== ROOT && !abs.startsWith(ROOT + sep)) {
      addError(file, lineNo, `저장소 밖을 가리키는 링크입니다: ${target}`);
    } else if (!existsSync(abs)) {
      addError(file, lineNo, `깨진 저장소 루트 기준 링크입니다: ${target}`);
    }
  } else {
    const abs = resolve(dirname(file), pathPart);
    if (abs !== ROOT && !abs.startsWith(ROOT + sep)) {
      addError(file, lineNo, `저장소 밖을 가리키는 상대 링크입니다: ${target}`);
    } else if (!existsSync(abs)) {
      addError(file, lineNo, `깨진 상대 링크입니다: ${target}`);
    }
  }
}

function checkLinks(file, strippedLines) {
  for (const { line, lineNo, code } of strippedLines) {
    if (code || !line.trim()) continue;

    for (const { re, label } of FORBIDDEN_PATTERNS) {
      if (re.test(line)) {
        addError(file, lineNo, `로컬 절대경로 패턴(${label})이 있습니다. 저장소 상대경로를 사용하세요.`);
      }
    }

    const linkRe = /!?\[[^\]]*\]\(\s*([^)\n]+?)\s*\)/g;
    let m;
    while ((m = linkRe.exec(line)) !== null) {
      checkLinkTarget(file, m[1], lineNo);
    }
  }
}

/* ------------------------------------------------------------------ */
/* 규칙 3: 하단 9컬럼 작업 이력표                                       */
/* ------------------------------------------------------------------ */

function splitTableRow(line) {
  let s = line.trim();
  if (s.startsWith('|')) s = s.slice(1);
  if (s.endsWith('|')) s = s.slice(0, -1);
  return s.split('|').map((cell) => cell.trim());
}

function normalizeCell(cell) {
  return cell.replace(/\*\*|__|`/g, '').trim();
}

function isSeparatorRow(cells) {
  return cells.length > 0 && cells.every((c) => /^:?-{2,}:?$/.test(c.replace(/\s/g, '')));
}

function isHistoryHeaderRow(line) {
  if (!line.includes('|')) return false;
  const cells = splitTableRow(line).map(normalizeCell);
  return cells.length === HISTORY_HEADER.length && cells.every((c, i) => c === HISTORY_HEADER[i]);
}

function checkHistoryTable(file, strippedLines) {
  let headerIdx = -1;
  for (let i = strippedLines.length - 1; i >= 0; i--) {
    const { line, code } = strippedLines[i];
    if (code) continue;
    if (isHistoryHeaderRow(line)) {
      headerIdx = i;
      break;
    }
  }
  if (headerIdx === -1) {
    addError(
      file,
      null,
      `하단 9컬럼 작업 이력표(| ${HISTORY_HEADER.join(' | ')} |)가 없습니다.`,
    );
    return;
  }

  const headerLineNo = strippedLines[headerIdx].lineNo;
  const sep = strippedLines[headerIdx + 1];
  if (!sep || sep.code || !isSeparatorRow(splitTableRow(sep.line))) {
    addError(file, headerLineNo, '작업 이력표 헤더 바로 아래에 구분선(|---|...)이 없습니다.');
    return;
  }

  let i = headerIdx + 2;
  let dataRows = 0;
  for (; i < strippedLines.length; i++) {
    const { line, code, lineNo } = strippedLines[i];
    if (code) break;
    if (!line.trim().startsWith('|')) break;
    const cells = splitTableRow(line);
    if (cells.length !== HISTORY_HEADER.length) {
      addError(
        file,
        lineNo,
        `작업 이력표 행의 열 수가 ${cells.length}개입니다(9개 필요).`,
      );
    }
    dataRows++;
  }

  if (dataRows === 0) {
    addError(file, headerLineNo, '작업 이력표에 최소 1개 이상의 작업 이력 행이 필요합니다.');
  }

  for (; i < strippedLines.length; i++) {
    const { line, code } = strippedLines[i];
    if (!code && line.trim() !== '') {
      addError(
        file,
        strippedLines[i].lineNo,
        '작업 이력표가 문서의 마지막에 있지 않습니다(표 아래에 다른 내용이 있습니다).',
      );
      break;
    }
  }
}

/* ------------------------------------------------------------------ */
/* 규칙 4: 주제 폴더 README_주제.md                                     */
/* ------------------------------------------------------------------ */

function checkTopicReadmes() {
  if (!existsSync(DOCS_DIR)) {
    errors.push(`  - docs/ — docs 폴더가 없습니다.`);
    return;
  }
  // docs/ 아래 모든 하위 폴더(2단계 포함)에 README_주제.md가 있어야 한다.
  const walk = (dir) => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      if (!entry.isDirectory() || entry.name.startsWith('.')) continue;
      const full = join(dir, entry.name);
      const readme = join(full, 'README_주제.md');
      if (!existsSync(readme)) {
        errors.push(
          `  - ${relPath(full)}/ — 폴더에 README_주제.md가 없습니다.`,
        );
      }
      walk(full);
    }
  };
  walk(DOCS_DIR);
}

/* ------------------------------------------------------------------ */
/* 규칙 6: 폴더 깊이 최대 2단계                                           */
/* ------------------------------------------------------------------ */

function checkMaxDepth(files) {
  for (const file of files) {
    const rel = relPath(file); // docs/...
    if (rel === 'docs/STATUS.md') continue;
    const parts = rel.split('/');
    // parts[0] = docs, 마지막 = 파일명. 폴더 깊이 = parts.length - 2
    const folderDepth = parts.length - 2;
    if (folderDepth > 2) {
      addError(
        file,
        null,
        `문서 폴더 깊이가 ${folderDepth}단계입니다(최대 2단계: docs/NN.분류/MM.하위/파일.md 까지).`,
      );
    }
  }
}

/* ------------------------------------------------------------------ */
/* 규칙 5: 회고 문서 Keep / Problem / Try                               */
/* ------------------------------------------------------------------ */

function checkRetroSections(file, rawLines) {
  const rel = relPath(file);
  if (!rel.startsWith('docs/03.개발/06.회고/')) return;
  const base = posix.basename(rel);
  if (base === 'README_주제.md' || base === 'README.md') return;

  const headings = rawLines.filter((l) => /^#{1,6}\s/.test(l.trim()));
  for (const keyword of ['Keep', 'Problem', 'Try']) {
    const found = headings.some((h) => new RegExp(keyword, 'i').test(h));
    if (!found) {
      addError(file, null, `회고 문서에 "${keyword}" 절(제목)이 없습니다.`);
    }
  }
}

/* ------------------------------------------------------------------ */
/* 실행                                                                */
/* ------------------------------------------------------------------ */

function main() {
  const files = collectMarkdown(DOCS_DIR);
  checkedFiles = files.length;

  for (const file of files) {
    const text = readFileSync(file, 'utf8');
    const rawLines = text.replace(/\r\n/g, '\n').split('\n');
    const strippedLines = stripCode(text);

    checkStatus(file, rawLines);
    checkLinks(file, strippedLines);
    checkHistoryTable(file, strippedLines);
    checkRetroSections(file, rawLines);
  }

  checkTopicReadmes();
  checkMaxDepth(files);

  console.log('🔎 실록셀록(llok) 하네스 검사');
  console.log(`   - 대상: docs/**/*.md ${checkedFiles}개 문서`);
  console.log('   - 규칙: status front matter · 상대경로 링크 · 하단 9컬럼 이력표 · README_주제.md(전체 폴더) · 회고 Keep/Problem/Try · 최대 2단계 깊이');

  if (errors.length > 0) {
    console.error(`\n❌ 오류 ${errors.length}건:`);
    console.error(errors.join('\n'));
    console.error('\n수정 후 `node scripts/check-harness.mjs`를 다시 실행해 주세요.');
    process.exit(1);
  }

  console.log('\n✅ 통과: 오류 0건');
}

main();
