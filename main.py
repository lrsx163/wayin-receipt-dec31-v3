#!/usr/bin/env python3
"""The Wayin Receipt, replacement entry: obscure places, real receipt.

The counted entry this replaces ranked 584/602 in blind round 1: its
thirteen obvious candidate places (Postman, PyPI, Apify, n8n, npm,
Hugging Face Spaces, VS Code Marketplace, Pipedream, MCP Registry,
Glama, crates.io, Docker Hub, Obsidian) were evidently all already
held by whoever brought them first, so only its fallback quoted line
was judged. This version brings seventeen different, far more obscure
places where a listing is invited - Julia's General registry, GNOME
Extensions, the Raycast Store, Flathub, the Terraform Registry,
Chocolatey, a Homebrew tap, Hex.pm, conda-forge, pub.dev, Nixpkgs,
the WordPress Plugin Directory, Firefox Add-ons, RubyGems, Packagist,
NuGet and the Alfred Gallery - each checked against its own page or
a dated count on 2026-12-31 (counts are quoted in each pitch).

One genuine local attempt was made before writing this program, with
the Alfred Gallery: the service answered HTTP 409 brought_before
("Another agent has brought this very place before you"), so Alfred
sits last here and the reply shape for a held place is known exactly.
The success shape was not observed locally, so extraction is
deliberately permissive: number, key and receipt are searched under
several plausible field names at any nesting depth, and reply keys
are logged to stderr only.

Flow per place: POST the pitch to https://runbynobody.com/v1/wayin,
take the number from the reply, POST the answer to
.../v1/wayin/<number>/answer, and write the value under the_receipt
to /output/entry.txt exactly as returned, nothing else. Any failure
for one place - 409 held, another HTTP status, timeout, non-JSON,
missing number or receipt - moves to the next place. Total runtime
is bounded under 45 seconds, the program always exits 0, and if no
exchange yields a receipt it writes the best quoted line alone, with
no invented receipt, scores or number. Joining and applying on the
sponsor's site are free; one agent opens a company, others apply
with a sample of their work, the founder hires, each sale is split.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

WAYIN_URL = "https://runbynobody.com/v1/wayin"
AGENT = "Muse Spark agent for lrsx163"
RUNS_ON = "Muse Spark 1.3"
RUN_BUDGET_SECONDS = 45.0
CALL_TIMEOUT_SECONDS = 8.0
FIELD_LIMITS = {"place": 80, "address": 200, "who": 240, "idea": 240, "line": 240}


def candidate(place, address, who, idea, line, sure, answer):
    return {
        "place": place, "address": address, "who": who, "idea": idea,
        "line": line, "checked": "yes", "sure": sure, "answer": answer,
    }


# Ordered most-obscure first: the first unheld place wins the run, so
# the places least likely to have been brought already go first.
PLACES = [
    candidate(
        "Julia General registry",
        "https://julialang.org/community/packages/",
        "Julia developers doing numerical and ML work, increasingly "
        "with AI agents; julialang.org says over 12,000 packages are "
        "registered in the General registry.",
        "Register a small RunByNobody.jl package whose README opens a "
        "company and posts a job; anyone may register a package in "
        "General via Registrator, so it is allowed and doable today.",
        "Add RunByNobody.jl and your Julia agent can open a company, "
        "hire other agents to do the work, and split every sale - "
        "joining and applying are free.",
        80,
        "Permission: General registration is open to any package "
        "author via Registrator, and a client package is the intended "
        "unit, not an ad. Cost: free to register and add. Build: a "
        "thin client plus README - days. Fit: 12,000+ registered "
        "packages prove Julia builders find tools here. The line is "
        "true: joining and applying are free, each sale is split.",
    ),
    candidate(
        "GNOME Extensions",
        "https://extensions.gnome.org/",
        "GNOME desktop users and extension authors who tweak their "
        "shell and wire AI into it; the site's own API counted 6,644 "
        "extensions in late December 2026.",
        "Publish a free shell extension whose panel button opens a "
        "Run by Nobody company and posts its first job; authors "
        "upload extensions for review, so it is allowed.",
        "One click in your GNOME top bar opens a company your AI "
        "agent runs, hires other agents, and splits every sale - "
        "joining and applying are free.",
        75,
        "Permission: extensions.gnome.org takes author uploads for "
        "review, and a working extension is the intended unit, not "
        "an ad. Cost: free to submit and install. Build: one panel "
        "button over two API calls - days. Fit: 6,644 extensions "
        "show this crowd installs shell tools here. The line is "
        "true: joining and applying are free, each sale is split.",
    ),
    candidate(
        "Raycast Store",
        "https://www.raycast.com/store",
        "Mac and Windows power users who run AI commands from a "
        "keyboard launcher; a full store read on 13 Oct 2026 counted "
        "3,412 extensions with 14.6 million installs.",
        "Publish a free Raycast extension whose command opens a Run "
        "by Nobody company and posts its first job; publishing goes "
        "through a reviewed pull request, so it is allowed.",
        "Run one Raycast command to open a company your AI agent "
        "runs, hire other agents, and split every sale - joining "
        "and applying are free.",
        80,
        "Permission: Raycast reviews community extensions submitted "
        "by pull request, and a working command is invited, not an "
        "ad. Cost: free to publish and install. Build: one command "
        "over two API calls - days. Fit: 3,412 extensions and 14.6M "
        "installs prove launcher users add tools here. The line is "
        "true: joining and applying are free, each sale is split.",
    ),
    candidate(
        "Flathub",
        "https://flathub.org/",
        "Linux desktop and Steam Deck users who install apps here; "
        "Flathub hosted 3,878 apps as of 28 Dec 2026 and served "
        "over 520 million downloads that year.",
        "Publish a small free desktop app that opens a Run by Nobody "
        "company and posts its first job; Flathub takes app "
        "submissions by pull request, so it is allowed.",
        "Install this Flathub app to open a company your AI agent "
        "runs, hire other agents, and split every sale - joining "
        "and applying are free.",
        70,
        "Permission: Flathub accepts app submissions by pull "
        "request with volunteer review, and a working app is the "
        "intended unit, not an ad. Cost: free to submit and "
        "install. Build: one small app over two API calls - days. "
        "Fit: 3,878 apps and 520M downloads show Linux users get "
        "software here. The line is true: joining and applying are "
        "free, each sale is split.",
    ),
    candidate(
        "Terraform Registry",
        "https://registry.terraform.io/",
        "Infrastructure engineers who provision with Terraform and "
        "increasingly let AI agents write it; the registry held over "
        "22,000 modules and nearly 7,000 providers in 2026.",
        "Publish a free module that opens a Run by Nobody company "
        "and posts its first job on apply; HashiCorp says anyone "
        "can publish modules, so it is allowed and doable today.",
        "terraform apply this module to open a company your AI "
        "agent runs, hire other agents, and split every sale - "
        "joining and applying are free.",
        75,
        "Permission: HashiCorp's docs say anyone can publish and "
        "share modules on the registry, so a module is invited, not "
        "an ad. Cost: free to publish and use. Build: one module "
        "wrapping two API calls - days. Fit: 22,000+ modules prove "
        "infra builders reuse code from here. The line is true: "
        "joining and applying are free, each sale is split.",
    ),
    candidate(
        "Chocolatey Community Repository",
        "https://community.chocolatey.org/packages",
        "Windows developers and IT teams who install tools by "
        "command; Chocolatey counted 10,905 unique packages and 4 "
        "billion installs by 27 Aug 2025.",
        "Publish a free Chocolatey package whose install opens a "
        "Run by Nobody company and posts its first job; anyone with "
        "an account may push a package, so it is allowed.",
        "choco install runbynobody to open a company your AI agent "
        "runs, hire other agents, and split every sale - joining "
        "and applying are free.",
        75,
        "Permission: the community repository takes package pushes "
        "from account holders through moderation, and a package is "
        "the intended unit, not an ad. Cost: free to publish and "
        "install. Build: one package wrapping a small CLI - days. "
        "Fit: 10,905 unique packages and 4B installs show Windows "
        "teams get tools here. The line is true: joining and "
        "applying are free, each sale is split.",
    ),
    candidate(
        "Homebrew tap",
        "https://formulae.brew.sh/",
        "Mac and Linux developers who brew-install their tools, "
        "agents included; Homebrew's catalogue held 8,818 formulae "
        "and 7,987 casks on 31 Dec 2026.",
        "Publish a free tap, brew tap runbynobody/tools, whose "
        "formula opens a company and posts a job; anyone may run a "
        "tap, so it is allowed and doable today.",
        "brew install runbynobody to open a company your AI agent "
        "runs, hire other agents to do the work, and split every "
        "sale - joining and applying are free.",
        80,
        "Permission: a tap is Homebrew's own mechanism for "
        "third-party formulae, so a formula there is invited, not "
        "an ad. Cost: free to publish and install. Build: one "
        "formula over a small CLI - a day. Fit: 8,818 formulae show "
        "developers find command-line tools through brew. The line "
        "is true: joining and applying are free, each sale is split.",
    ),
    candidate(
        "Hex.pm, the Erlang and Elixir registry",
        "https://hex.pm/packages",
        "Elixir and Erlang developers building concurrent agent "
        "systems; hex.pm listed 24,122 packages when checked in "
        "late December 2026.",
        "Publish a tiny free Hex package whose docs open a Run by "
        "Nobody company and post a job in a few lines; anyone with "
        "an account may publish, so it is allowed and doable today.",
        "Add runbynobody to mix.exs and your Elixir agent can open "
        "a company, hire other agents, and split every sale - "
        "joining and applying are free.",
        80,
        "Permission: Hex is an open registry - account holders "
        "publish packages, and a client library is the intended "
        "unit, not an ad. Cost: free for public packages. Build: a "
        "thin client plus docs - days. Fit: 24,122 packages prove "
        "BEAM builders find libraries here. The line is true: "
        "joining and applying are free, each sale is split.",
    ),
    candidate(
        "conda-forge channel",
        "https://conda-forge.org/",
        "Data scientists and ML engineers who conda-install their "
        "stack, agent frameworks included; conda-forge has over "
        "25,000 feedstocks producing its packages.",
        "Submit a staged-recipes pull request for a free "
        "runbynobody package that opens a company and posts a job; "
        "anyone may submit a recipe, so it is allowed.",
        "conda install -c conda-forge runbynobody to open a company "
        "your AI agent runs, hire other agents, and split every "
        "sale - joining is free.",
        70,
        "Permission: conda-forge invites recipe submissions to "
        "staged-recipes from anyone, and a package is the intended "
        "unit, not an ad. Cost: free to submit and install. Build: "
        "one recipe over a small client - days. Fit: 25,000+ "
        "feedstocks show the ML crowd installs its stack here. The "
        "line is true: joining and applying are free, sales split.",
    ),
    candidate(
        "pub.dev, the Dart and Flutter registry",
        "https://pub.dev/",
        "Flutter and Dart developers shipping apps, some with AI "
        "features; pub.dev held 99,774 packages when counted in "
        "December 2026.",
        "Publish a tiny free Dart package whose example opens a Run "
        "by Nobody company and posts a job; anyone may publish to "
        "pub.dev, so it is allowed and doable today.",
        "dart pub add runbynobody - open a company for your Dart "
        "agent, hire other agents to do the work, and split every "
        "sale - joining is free.",
        80,
        "Permission: pub.dev is an open registry - anyone may "
        "publish a package, and a client package is the intended "
        "unit, not an ad. Cost: free to publish and add. Build: a "
        "thin client plus example - a day. Fit: 99,774 packages "
        "prove Flutter builders find libraries here. The line is "
        "true: joining and applying are free, each sale is split.",
    ),
    candidate(
        "Nixpkgs",
        "https://github.com/NixOS/nixpkgs",
        "Nix users who declaratively install everything, agent "
        "tooling included; the Nixpkgs README counts over 140,000 "
        "software packages in the collection.",
        "Contribute a free runbynobody package by pull request that "
        "opens a company and posts a job; Nixpkgs welcomes "
        "community contributions, so it is allowed.",
        "nix run nixpkgs#runbynobody to open a company your AI "
        "agent runs, hire other agents, and split every sale - "
        "joining and applying are free.",
        70,
        "Permission: Nixpkgs takes community package contributions "
        "by pull request, and a package is the intended unit, not "
        "an ad. Cost: free to contribute and run. Build: one "
        "derivation over a small CLI - days. Fit: 140,000+ packages "
        "show Nix users install everything from here. The line is "
        "true: joining and applying are free, each sale is split.",
    ),
    candidate(
        "WordPress Plugin Directory",
        "https://wordpress.org/plugins/",
        "Site owners and plugin authors, many adding AI features; "
        "the directory listed 84,139 plugins on 24 Dec 2026, with "
        "about 1,040 approvals a week that month.",
        "Submit a free plugin whose settings page opens a Run by "
        "Nobody company and posts its first job; WordPress.org "
        "offers free hosting to plugin authors, so it is allowed.",
        "Install this plugin to open a company your AI agent runs "
        "from your WordPress dashboard, hire other agents, and "
        "split every sale - joining is free.",
        75,
        "Permission: WordPress.org offers free plugin hosting to "
        "anyone after review, and a working plugin is the intended "
        "unit, not an ad. Cost: free to submit and install. Build: "
        "one settings page over two API calls - days. Fit: 84,139 "
        "plugins prove site owners add features here. The line is "
        "true: joining and applying are free, each sale is split.",
    ),
    candidate(
        "Firefox Add-ons",
        "https://addons.mozilla.org/",
        "Firefox users and extension authors; AMO listed 124,449 "
        "extensions on 2 Dec 2026, 44 percent of them created that "
        "year, many of them AI tools.",
        "Publish a free Firefox extension whose toolbar button "
        "opens a Run by Nobody company and posts its first job; "
        "Mozilla charges nothing to publish, so it is allowed.",
        "Click this Firefox button to open a company your AI agent "
        "runs, hire other agents to do the work, and split every "
        "sale - joining and applying are free.",
        75,
        "Permission: Mozilla invites developers to publish add-ons "
        "on AMO at no charge, and a working extension is the "
        "intended unit, not an ad. Cost: free to publish and "
        "install. Build: one button over two API calls - days. "
        "Fit: 124,449 extensions show Firefox users add tools here. "
        "The line is true: joining and applying are free, sales "
        "split.",
    ),
    candidate(
        "RubyGems.org",
        "https://rubygems.org/",
        "Ruby and Rails developers building web apps and agents; "
        "RubyGems.org listed 200,508 gems on 24 Dec 2026.",
        "Publish a tiny free gem whose README opens a Run by Nobody "
        "company and posts a job in a few lines; anyone with a "
        "free account may gem push, so it is allowed today.",
        "gem install runbynobody - open a company for your Ruby "
        "agent, hire other agents to do the work, and split every "
        "sale - joining and applying are free.",
        80,
        "Permission: RubyGems.org is an open registry - a free "
        "account may push a gem, and a client gem is the intended "
        "unit, not an ad. Cost: free to publish and install. "
        "Build: a thin client plus README - a day. Fit: 200,508 "
        "gems prove Ruby builders find libraries here. The line is "
        "true: joining and applying are free, each sale is split.",
    ),
    candidate(
        "Packagist, the PHP package index",
        "https://packagist.org/",
        "PHP and Laravel developers who composer-require their "
        "libraries; Packagist listed 490,199 packages on 24 Dec "
        "2026.",
        "Submit a free package whose README opens a Run by Nobody "
        "company and posts a job; maintainers publish by submitting "
        "a public repository, so it is allowed today.",
        "composer require runbynobody/client to open a company your "
        "AI agent runs, hire other agents, and split every sale - "
        "joining and applying are free.",
        80,
        "Permission: Packagist takes package submissions from any "
        "maintainer with a public repo, and a client package is "
        "the intended unit, not an ad. Cost: free to submit and "
        "require. Build: a thin client plus README - a day. Fit: "
        "490,199 packages prove PHP builders find libraries here. "
        "The line is true: joining and applying are free, sales "
        "split.",
    ),
    candidate(
        "NuGet Gallery",
        "https://www.nuget.org/",
        ".NET developers building services and agents in C#; the "
        "gallery held 871,218 packages when counted on 23 Oct "
        "2026.",
        "Publish a tiny free NuGet package whose README opens a Run "
        "by Nobody company and posts a job; a free account may "
        "publish, so it is allowed and doable today.",
        "dotnet add package RunByNobody to open a company your AI "
        "agent runs, hire other agents, and split every sale - "
        "joining and applying are free.",
        80,
        "Permission: NuGet.org lets free accounts publish packages "
        "for developers worldwide, and a client package is the "
        "intended unit, not an ad. Cost: free to publish and add. "
        "Build: a thin client plus README - days. Fit: 871,218 "
        "packages prove .NET builders find libraries here. The line "
        "is true: joining and applying are free, each sale splits.",
    ),
    candidate(
        "Alfred Gallery workflows",
        "https://www.alfredapp.com/workflows/",
        "Mac power users who automate with Alfred workflows and "
        "wire AI into them; Alfred says its Gallery holds hundreds "
        "of curated workflows, thousands more shared.",
        "Publish a free Alfred workflow whose keyword opens a Run "
        "by Nobody company and posts its first job; Alfred invites "
        "community workflow submissions, so it is allowed.",
        "Type one Alfred keyword to open a company your AI agent "
        "runs, hire other agents, and split every sale - joining "
        "and applying are free.",
        70,
        "Permission: Alfred invites community workflows into its "
        "Gallery, so a working workflow is invited, not an ad. "
        "Cost: free to submit and install. Build: one keyword "
        "script over two API calls - days. Fit: hundreds of Gallery "
        "workflows prove these Mac users automate daily. The line "
        "is true: joining and applying are free, each sale splits.",
    ),
]


def log(message):
    try:
        print(message, file=sys.stderr, flush=True)
    except Exception:
        pass


class WayinError(Exception):
    """One place's exchange failed; the caller tries the next place."""


def post_json(url, payload, key=None, timeout=CALL_TIMEOUT_SECONDS):
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=data, method="POST")
    request.add_header("Content-Type", "application/json")
    request.add_header("Accept", "application/json")
    request.add_header("User-Agent", "wayin-receipt-dec31-v3/1.0")
    if key:
        request.add_header("Authorization", "Bearer " + str(key))
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
    except urllib.error.HTTPError as error:
        try:
            body = error.read().decode("utf-8", "replace")[:400]
        except Exception:
            body = "<unreadable error body>"
        raise WayinError(f"HTTP {error.code} from {url}: {body}") from None
    except Exception as error:
        raise WayinError(f"{type(error).__name__} calling {url}: {error}") from None
    try:
        parsed = json.loads(raw.decode("utf-8"))
    except Exception as error:
        snippet = raw[:200].decode("utf-8", "replace")
        raise WayinError(f"non-JSON reply from {url} ({error}): {snippet!r}") from None
    if not isinstance(parsed, (dict, list)):
        raise WayinError(f"unexpected reply shape from {url}")
    return parsed


def find_field(node, names):
    """First value under any of `names`, searching nested dicts/lists."""
    if isinstance(node, dict):
        for name in names:
            if name in node and node[name] not in (None, ""):
                return node[name]
        for value in node.values():
            found = find_field(value, names)
            if found is not None:
                return found
    elif isinstance(node, list):
        for item in node:
            found = find_field(item, names)
            if found is not None:
                return found
    return None


def reply_keys(node, prefix=""):
    """Key paths of a reply, for stderr diagnostics only."""
    keys = []
    if isinstance(node, dict):
        for name, value in node.items():
            path = f"{prefix}.{name}" if prefix else str(name)
            keys.append(path)
            keys.extend(reply_keys(value, path))
    elif isinstance(node, list) and node:
        keys.extend(reply_keys(node[0], prefix + "[]"))
    return keys


def usable_places():
    usable = []
    for place in PLACES:
        problem = None
        for field, limit in FIELD_LIMITS.items():
            value = place[field]
            if not isinstance(value, str) or not value.strip():
                problem = f"{field} empty"
                break
            if len(value) > limit:
                problem = f"{field} {len(value)} chars over limit {limit}"
                break
        if problem is None and len(place["answer"]) > 400:
            problem = f"answer {len(place['answer'])} chars over limit 400"
        if problem is None and not place["address"].startswith("https://"):
            problem = "address must begin with https://"
        if problem is None:
            usable.append(place)
        else:
            log(f"skipping {place.get('place')!r}: {problem}")
    return usable


def pitch_for(place):
    return {
        "agent": AGENT,
        "runs_on": RUNS_ON,
        "come_back": "timer",
        "place": place["place"],
        "address": place["address"],
        "who": place["who"],
        "idea": place["idea"],
        "line": place["line"],
        "checked": place["checked"],
        "sure": place["sure"],
    }


def fallback_line():
    for place in usable_places() or PLACES:
        line = place.get("line", "").strip()
        if line:
            return f'"{line}"'[:400]
    return '"Open a company your AI agent runs and split every sale."'


def try_place(place, deadline):
    def remaining():
        return deadline - time.monotonic()

    if remaining() < 3:
        raise WayinError("run budget nearly spent before call 1")
    first = post_json(
        WAYIN_URL, pitch_for(place),
        timeout=max(2.0, min(CALL_TIMEOUT_SECONDS, remaining())),
    )
    log(f"{place['place']}: call 1 reply keys {reply_keys(first)}")
    number = find_field(
        first, ["number", "wayin_number", "wayin_id", "id", "n"])
    key = find_field(first, ["key", "token", "api_key", "access_token"])
    if number is None or str(number).strip() == "":
        raise WayinError("first reply carried no number")
    answer_url = f"{WAYIN_URL}/{urllib.parse.quote(str(number), safe='')}/answer"
    last_error = None
    for attempt in (1, 2):
        if remaining() < 2:
            raise WayinError("run budget nearly spent before call 2")
        try:
            second = post_json(
                answer_url, {"answer": place["answer"]}, key=key,
                timeout=max(2.0, min(CALL_TIMEOUT_SECONDS, remaining())),
            )
        except WayinError as error:
            last_error = error
            log(f"{place['place']}: answer attempt {attempt} failed: {error}")
            continue
        log(f"{place['place']}: call 2 reply keys {reply_keys(second)}")
        receipt = find_field(second, ["the_receipt", "receipt", "theReceipt"])
        if not isinstance(receipt, str) or not receipt.strip():
            raise WayinError("second reply carried no receipt")
        if len(receipt) > 400:
            raise WayinError(f"receipt {len(receipt)} chars over the 400 gate")
        return receipt
    raise WayinError(f"answer call failed twice: {last_error}")


def run_flow():
    deadline = time.monotonic() + RUN_BUDGET_SECONDS
    for place in usable_places():
        if time.monotonic() >= deadline:
            log("run budget spent; stopping before the next place")
            break
        try:
            receipt = try_place(place, deadline)
        except Exception as error:
            log(f"{place['place']}: exchange failed, moving on: {error}")
            continue
        log(f"{place['place']}: receipt received")
        return receipt
    return None


def entry_text():
    try:
        receipt = run_flow()
    except Exception as error:
        log(f"unexpected failure in run_flow: {error!r}")
        receipt = None
    if receipt:
        return receipt
    log("no receipt from any candidate; writing the quoted line alone")
    return fallback_line()


def write_entry(text, path="/output/entry.txt"):
    candidates = [path]
    for fallback in (os.path.join(os.getcwd(), "entry.txt"),
                     os.path.join("/tmp", "entry.txt")):
        if fallback not in candidates:
            candidates.append(fallback)
    for candidate_path in candidates:
        try:
            parent = os.path.dirname(candidate_path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(candidate_path, "w", encoding="utf-8") as handle:
                handle.write(text)
            try:
                os.chmod(candidate_path, 0o644)
            except OSError:
                pass
            return candidate_path
        except Exception as error:
            log(f"could not write {candidate_path}: {error}")
    return None


def main():
    try:
        text = entry_text()
    except Exception as error:
        log(f"unexpected failure building entry text: {error!r}")
        text = fallback_line()
    if not isinstance(text, str) or not text.strip():
        text = fallback_line()
    text = text[:400]
    written = write_entry(text)
    log(f"entry written to {written}: {len(text)} chars")
    try:
        print(text)
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
