/* INF230 teaching workspace: Turtle parser and triple checker.
   Shared by every lesson that asks the user to write TTL.

   TtlCheck.mount(el, spec)
     spec = {
       start:  string placed in the textarea to begin with,
       checks: [ { want: [subject, predicate, object], why: string } ]
     }
   A term in `want` is either null, meaning any term matches, or a string that
   the normaliser below reduces to a comparison key. Standard vocabularies keep
   their prefix, so "rdfs:domain" only matches rdfs:domain. Everything else
   compares on the local name in lower case, so the user may pick any namespace.

   The parser is deliberately small. It covers the Turtle a lesson needs:
   prefixes, IRIs, prefixed names, the `a` keyword, literals with language tags
   and datatypes, the `;` and `,` shorthand, and bracketed blank nodes treated
   as one opaque term. It is not a conforming Turtle processor. Protégé is.
*/

const TtlCheck = (function () {
  const VOCAB = ["rdf", "rdfs", "owl", "xs", "xsd", "skos", "dc", "dcterms", "sh"];
  const NS = {
    "http://www.w3.org/1999/02/22-rdf-syntax-ns#": "rdf",
    "http://www.w3.org/2000/01/rdf-schema#": "rdfs",
    "http://www.w3.org/2002/07/owl#": "owl",
    "http://www.w3.org/2001/XMLSchema#": "xs",
    "http://www.w3.org/2004/02/skos/core#": "skos"
  };

  /* Remove comments without touching a # inside an IRI or a string. */
  function stripComments(src) {
    let out = "";
    let i = 0;
    while (i < src.length) {
      const c = src[i];
      if (c === "<") {
        const end = src.indexOf(">", i);
        if (end === -1) { out += src.slice(i); break; }
        out += src.slice(i, end + 1);
        i = end + 1;
        continue;
      }
      if (src.startsWith('"""', i) || src.startsWith("'''", i)) {
        const q = src.substr(i, 3);
        const end = src.indexOf(q, i + 3);
        if (end === -1) { out += src.slice(i); break; }
        out += src.slice(i, end + 3);
        i = end + 3;
        continue;
      }
      if (c === '"' || c === "'") {
        let j = i + 1;
        while (j < src.length && src[j] !== c) {
          if (src[j] === "\\") j += 1;
          j += 1;
        }
        out += src.slice(i, j + 1);
        i = j + 1;
        continue;
      }
      if (c === "#") {
        while (i < src.length && src[i] !== "\n") i += 1;
        continue;
      }
      out += c;
      i += 1;
    }
    return out;
  }

  /* Split into tokens, keeping [...] and (...) groups and literals whole. */
  function tokenize(src) {
    const toks = [];
    let i = 0;
    while (i < src.length) {
      const c = src[i];
      if (/\s/.test(c)) { i += 1; continue; }
      if (c === "<") {
        const end = src.indexOf(">", i);
        if (end === -1) throw new Error("En IRI mangler avsluttende >.");
        toks.push(src.slice(i, end + 1));
        i = end + 1;
        continue;
      }
      if (src.startsWith('"""', i) || src.startsWith("'''", i)) {
        const q = src.substr(i, 3);
        const end = src.indexOf(q, i + 3);
        if (end === -1) throw new Error("En tekstverdi mangler avsluttende " + q + ".");
        i = end + 3;
        let lit = '"..."';
        while (i < src.length && /[@^a-zA-Z0-9:_\-<>#\/\.]/.test(src[i])) { lit += src[i]; i += 1; }
        toks.push(lit);
        continue;
      }
      if (c === '"' || c === "'") {
        let j = i + 1;
        let val = "";
        while (j < src.length && src[j] !== c) {
          if (src[j] === "\\") { val += src[j + 1] || ""; j += 2; continue; }
          val += src[j];
          j += 1;
        }
        if (j >= src.length) throw new Error("En tekstverdi mangler avsluttende " + c + ".");
        i = j + 1;
        let suffix = "";
        while (i < src.length && /[@^a-zA-Z0-9:_\-<>#\/\.]/.test(src[i])) {
          if (src[i] === "." && !/[@^]/.test(suffix)) break;
          suffix += src[i];
          i += 1;
        }
        toks.push('"' + val + '"' + suffix);
        continue;
      }
      if (c === "[" || c === "(") {
        const close = c === "[" ? "]" : ")";
        let depth = 0;
        let j = i;
        while (j < src.length) {
          if (src[j] === c) depth += 1;
          else if (src[j] === close) { depth -= 1; if (depth === 0) break; }
          j += 1;
        }
        if (depth !== 0) throw new Error("En " + c + " mangler avsluttende " + close + ".");
        toks.push(src.slice(i, j + 1));
        i = j + 1;
        continue;
      }
      if (c === ";" || c === "," || c === "]" || c === ")") { toks.push(c); i += 1; continue; }
      if (c === ".") {
        const next = src[i + 1];
        if (next === undefined || /[\s;,\]\)]/.test(next)) { toks.push("."); i += 1; continue; }
      }
      let j = i;
      while (j < src.length && !/[\s;,\[\]\(\)]/.test(src[j])) {
        if (src[j] === "." && (j + 1 >= src.length || /[\s;,\]\)]/.test(src[j + 1]))) break;
        j += 1;
      }
      toks.push(src.slice(i, j));
      i = j;
    }
    return toks;
  }

  /* Reduce a term to a comparison key. */
  function key(term, prefixes) {
    if (term === null || term === undefined) return null;
    let t = String(term).trim();
    if (t === "a") return "rdf:type";
    if (t.startsWith('"') || t.startsWith("'")) {
      const m = t.match(/^["']([\s\S]*)["']([\s\S]*)$/);
      const val = m ? m[1] : t;
      let suffix = m ? m[2] : "";
      if (suffix.startsWith("^^")) suffix = "^^" + key(suffix.slice(2), prefixes);
      return '"' + val + '"' + suffix;
    }
    if (t.startsWith("[")) return "[]";
    if (t.startsWith("<") && t.endsWith(">")) {
      const iri = t.slice(1, -1);
      for (const base in NS) {
        if (iri.startsWith(base)) return NS[base] + ":" + iri.slice(base.length);
      }
      const local = iri.split(/[#\/]/).pop();
      return local.toLowerCase();
    }
    const colon = t.indexOf(":");
    if (colon >= 0) {
      const p = t.slice(0, colon);
      const local = t.slice(colon + 1);
      if (p === "xsd") return "xs:" + local;
      if (VOCAB.indexOf(p) >= 0) return p + ":" + local;
      if (prefixes && prefixes[p]) {
        for (const base in NS) {
          if (prefixes[p] === base) return NS[base] + ":" + local;
        }
      }
      return local.toLowerCase();
    }
    return t.toLowerCase();
  }

  /* Turn TTL source into a list of normalised triples. */
  function parse(src) {
    const prefixes = {};
    const toks = tokenize(stripComments(src));
    const triples = [];
    let i = 0;

    while (i < toks.length) {
      const head = toks[i];

      if (/^@?prefix$/i.test(head) || /^PREFIX$/i.test(head)) {
        const p = (toks[i + 1] || "").replace(/:$/, "");
        const iri = (toks[i + 2] || "").replace(/^<|>$/g, "");
        prefixes[p] = iri;
        i += 3;
        if (toks[i] === ".") i += 1;
        continue;
      }
      if (/^@?base$/i.test(head) || /^BASE$/i.test(head)) {
        i += 2;
        if (toks[i] === ".") i += 1;
        continue;
      }
      if (head === ".") { i += 1; continue; }

      const subject = head;
      i += 1;
      let predicate = null;

      while (i < toks.length && toks[i] !== ".") {
        if (toks[i] === ";") {
          predicate = null;
          i += 1;
          continue;
        }
        if (toks[i] === ",") { i += 1; continue; }
        if (predicate === null) {
          predicate = toks[i];
          i += 1;
          continue;
        }
        triples.push([
          key(subject, prefixes),
          key(predicate, prefixes),
          key(toks[i], prefixes)
        ]);
        i += 1;
      }
      i += 1;
    }
    return { triples: triples, prefixes: prefixes };
  }

  function matches(triples, want, prefixes) {
    const w = want.map(function (t) { return key(t, prefixes); });
    return triples.some(function (tr) {
      return (w[0] === null || tr[0] === w[0])
        && (w[1] === null || tr[1] === w[1])
        && (w[2] === null || tr[2] === w[2]);
    });
  }

  function mount(el, spec) {
    const wrap = document.createElement("div");
    wrap.className = "ttl-ex";

    const ta = document.createElement("textarea");
    ta.spellcheck = false;
    ta.value = spec.start || "";
    wrap.appendChild(ta);

    const bar = document.createElement("div");
    bar.className = "ttl-bar";
    const run = document.createElement("button");
    run.type = "button";
    run.className = "ttl-btn";
    run.textContent = "Sjekk";
    const reset = document.createElement("button");
    reset.type = "button";
    reset.className = "ttl-btn secondary";
    reset.textContent = "Start på nytt";
    const tally = document.createElement("span");
    tally.className = "ttl-tally";
    bar.appendChild(run);
    bar.appendChild(reset);
    bar.appendChild(tally);
    wrap.appendChild(bar);

    const err = document.createElement("p");
    err.className = "ttl-err";
    err.hidden = true;
    wrap.appendChild(err);

    const results = document.createElement("ul");
    results.className = "ttl-results";
    wrap.appendChild(results);

    function check() {
      results.innerHTML = "";
      err.hidden = true;
      let parsed;
      try {
        parsed = parse(ta.value);
      } catch (e) {
        err.textContent = "Syntaksfeil: " + e.message + " Protégé ville avvist fila her.";
        err.hidden = false;
        tally.textContent = "";
        return;
      }
      let passed = 0;
      spec.checks.forEach(function (c) {
        const ok = matches(parsed.triples, c.want, parsed.prefixes);
        if (ok) passed += 1;
        const li = document.createElement("li");
        li.className = ok ? "pass" : "fail";
        li.textContent = c.why;
        if (!ok && c.hint) {
          const span = document.createElement("span");
          span.className = "why";
          span.textContent = c.hint;
          li.appendChild(span);
        }
        results.appendChild(li);
      });
      tally.textContent = passed + " av " + spec.checks.length + " påstander er på plass."
        + (passed === spec.checks.length ? " Ferdig." : "");
    }

    run.addEventListener("click", check);
    reset.addEventListener("click", function () {
      ta.value = spec.start || "";
      results.innerHTML = "";
      err.hidden = true;
      tally.textContent = "";
    });

    el.replaceWith(wrap);
  }

  function auto() {
    document.querySelectorAll("[data-ttl]").forEach(function (el) {
      mount(el, JSON.parse(el.getAttribute("data-ttl")));
    });
  }

  return { mount: mount, auto: auto, parse: parse, key: key };
})();

document.addEventListener("DOMContentLoaded", TtlCheck.auto);
