# Hi, I'm Chad Hage!

- :cloud: I'm a **technology strategist, engineering leader, and inventor**,
  currently working in **Cloud & AI at Microsoft**. I help teams turn complex
  technology into practical outcomes.
- :tv: Before Microsoft, I led **worldwide platform engineering at Nielsen**,
  working on measurement technology across film, television, radio, web,
  mobile, and cross-device platforms.
- :bulb: I'm an inventor or co-inventor on **31 patents**, with work spanning
  AI, machine vision, audio processing, and signal processing. I also guided a
  **200-engineer department** through innovation and IP harvesting that produced
  **400+ patent disclosures**.
- :rocket: I've helped migrate **more than a million servers** from on-premises
  to the cloud and between clouds, and modernize **about 1.5 million user
  experiences**.
- :globe_with_meridians: I spent **six years involved with the W3C**, serving on
  the Advisory Committee and co-chairing the Web & TV Interest Group. Privacy
  protection has been an important part of that work.
- :hammer_and_wrench: I share hands-on learning through projects like
  [Microservices on Azure](https://github.com/chadhage/microservices-on-azure),
  [Containers to AKS](https://github.com/chadhage/aks-zero-to-hero-with-labs),
  and an
  [Enterprise Agent ID Field Guide](https://github.com/chadhage/agentid-in-the-enterprise).
- :microphone: I speak about **AI and the future of software engineering,
  cloud architecture, and technical leadership**, with audiences at W3C, IEEE,
  Agile Alliance, DevOps Days, and Tampa Bay technology communities.
- :seedling: Beyond architecture, I mentor and coach **USF capstone seniors**
  and support **Plato Academy's athletics and digital information technology
  programs**, **Feeding Tampa Bay**, and the local technology community.
- :zap: **Fun fact:** My architecture work has taken me to solutions operating
  **on land, in the air, and subsea**.
- :mailbox: Building something, solving a tough problem, or looking to compare
  notes? Reach me via [chadhage.com](https://chadhage.com),
  [aka.ms/chad.a.hage](https://aka.ms/chad.a.hage), or
  find me at [chadhage.github.io](https://chadhage.github.io/).

## Projects gallery

The [projects page](./site/projects.html) includes all public repositories owned
by [chadhage](https://github.com/chadhage?tab=repositories), including forks and
early-stage placeholders. It is a static gallery that
works when opened directly as a local file, without a GitHub API request. When
refreshing the gallery, compare it with the complete public repository list,
adding, removing, or renaming cards as needed.
Include a GitHub Pages link only when the repository has a published site, using
its current published URL. Keep the cards ordered newest to oldest by repository
creation date; the projects page also provides alphabetical and both chronological
sort directions.

## Repository gallery automation

The GitHub Actions workflow in [pages.yml](./.github/workflows/pages.yml) rebuilds
the projects gallery from public repositories owned by `chadhage` every six hours,
on manual dispatch, on repository push, and when a `repository-created` or
`sync-projects` repository-dispatch event is received. Existing custom card titles
and descriptions are preserved; newly discovered repositories receive a generated
title and description fallback. All public repositories owned by `chadhage` are
included, including forks; private repositories are omitted.

## Resume photo

The [resume](./site/resume.html) shows the profile photo by default. Use
[`?avatar.visible=false`](./site/resume.html?avatar.visible=false) to hide it,
including when printing or saving as PDF. If the URL already has query
parameters, append `&avatar.visible=false` instead.
