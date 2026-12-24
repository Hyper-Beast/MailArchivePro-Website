# MailArchive Pro · Free OST & PST Viewer for Windows

Open [OST](https://mailarchivepro.kirin.work/ost-viewer/) and [PST](https://mailarchivepro.kirin.work/pst-viewer/) files without installing Outlook or signing in to a mailbox. Read and search all accessible mail for free, including MSG and EML files. The [Outlook-style reading pane](https://mailarchivepro.kirin.work/email-rendering/) displays HTML messages with tables and inline images.

![MailArchive Pro showing PST folders, the message list and an HTML email with an inline illustration, a table and a CSV attachment](assets/en-US-5.webp)

- [Open an orphaned OST](https://mailarchivepro.kirin.work/orphaned-ost/) or [prepare for offline reading](https://mailarchivepro.kirin.work/open-ost-offline/).
- [Compare OST and PST](https://mailarchivepro.kirin.work/ost-vs-pst/) and [convert OST to PST for free](https://mailarchivepro.kirin.work/ost-to-pst/).
- [Repair](https://mailarchivepro.kirin.work/free-pst-repair/), [split](https://mailarchivepro.kirin.work/pst-splitter/) or [merge](https://mailarchivepro.kirin.work/pst-merger/) PST files for free without usage limits in the desktop app.

## Ask AI to search your mail in version 2.0

Connect **Codex, Claude Desktop or DeepSeek Harness** to [19 local MCP tools](https://mailarchivepro.kirin.work/ai-mcp/). Give your client the paths of two local mailboxes and try this request.

> Search both mailboxes for PDF invoices with mailarchive_pro. List the sender, date and filename. Flag duplicate attachments and incomplete results. Wait for me to confirm the output folder before saving anything.

MailArchive Pro processes mail locally and does not upload your messages or attachments. Ordinary desktop mail processing works offline with the required components and a valid cached Store license.

Connect only an AI client you trust. It can read messages and write files using your Windows permissions. It may send message content, file paths and results to its model provider. The provider may retain that data or use it for model training, depending on its terms, your account type and your privacy settings. [Privacy](https://mailarchivepro.kirin.work/privacy/)

**[Get the Windows app on Microsoft Store](https://apps.microsoft.com/detail/9nf5ljnfhjbg)** · [Website](https://mailarchivepro.kirin.work/) · [FAQ](https://mailarchivepro.kirin.work/faq/) · [What’s new](https://mailarchivepro.kirin.work/changelog/)

## Feedback and support

- [Report a bug](https://github.com/Hyper-Beast/MailArchivePro-Website/issues/new?template=bug.yml) with the version, file type and steps to reproduce.
- [Request a feature](https://github.com/Hyper-Beast/MailArchivePro-Website/issues/new?template=feature.yml) and describe the task you want to complete.
- [Ask the community](https://github.com/Hyper-Beast/MailArchivePro-Website/discussions) about using the app.

**All posts are public.** Please use fictional examples. Never upload real mail archives, messages, attachments, private screenshots, dumps or logs. Remove names, email addresses, subjects and local paths from error messages. Feedback is welcome in any language.

## Free tools and optional lifetime purchase

| Task | Free | Lifetime unlock |
| --- | --- | --- |
| [Convert OST to PST](https://mailarchivepro.kirin.work/ost-to-pst/) | Free, Unlimited | Same as Free |
| [Recover verified messages to a new PST](https://mailarchivepro.kirin.work/free-pst-repair/) | Free, Unlimited | Same as Free |
| [Read individual MSG and EML files](https://mailarchivepro.kirin.work/msg-eml-viewer/) | Free, Unlimited | Same as Free |
| [Check, split or merge PSTs](https://mailarchivepro.kirin.work/free-pst-tools/) | Free, Unlimited | Same as Free |
| View and search OST or PST folders | Free, Unlimited | Same as Free |
| [List and search mailbox attachments](https://mailarchivepro.kirin.work/attachment-center/) | All eligible attachments | Same as Free |
| [Export MSG, EML or PDF](https://mailarchivepro.kirin.work/email-export/) | 20 messages in total | Unlimited |
| Open attachments externally or save them | 20 in total | Unlimited |
| [AI search and other AI operations](https://mailarchivepro.kirin.work/ai-mcp/) | 50 in total | Unlimited |
| [Search multiple mailboxes together](https://mailarchivepro.kirin.work/multi-mailbox-search/) | 2 per search | No free-edition cap |

The free allowances apply across mailboxes and clients for the current Windows user and survive reinstallation. Each message in a combined PDF counts. Saving an attachment counts each time. Reopening identical content externally is free. A single attachment can be up to 150 MiB.

Search, duplicate checks, CSV manifests and OST/PST operations invoked through MCP count toward the 50 operations. A prompt can trigger multiple operations. Paging, reading results and checking progress are free. MCP message and attachment exports use only their respective shared allowances.

One in-app purchase removes the free-edition limits for life. Existing lifetime purchases remain valid in 2.0. There is no subscription. Check Microsoft Store for local pricing and promotions. [Compare features](https://mailarchivepro.kirin.work/pricing/).

Conversion works with locally cached data in supported files. Repair writes verified messages and their readable attachments to a new PST. Some damaged items may be unrecoverable. Installation, components and Store license checks may require internet access. [Privacy](https://mailarchivepro.kirin.work/privacy/)

## About this repository

This repository contains the public website and feedback forms. The Windows application is distributed separately through Microsoft Store. For the open-source command-line converter, see [OST2PST](https://github.com/Hyper-Beast/OST2PST).

The site is available in [English](https://mailarchivepro.kirin.work/), [简体中文](https://mailarchivepro.kirin.work/zh-cn/), [繁體中文](https://mailarchivepro.kirin.work/zh-tw/), [日本語](https://mailarchivepro.kirin.work/ja-jp/), [한국어](https://mailarchivepro.kirin.work/ko-kr/), [Deutsch](https://mailarchivepro.kirin.work/de-de/), [Français](https://mailarchivepro.kirin.work/fr-fr/), [Italiano](https://mailarchivepro.kirin.work/it-it/), [Español](https://mailarchivepro.kirin.work/es-es/) and [Português](https://mailarchivepro.kirin.work/pt-br/).

### Build and preview

This repository is the authoritative website source. Before starting or resuming changes, run
`git fetch origin`, compare your branch with `origin/main`, and preserve any local edits while
incorporating newer remote changes. Build and test here; generated publishing archives and
copies in other projects are snapshots, not the starting point for future website work.

Add new versions to `changelog.json` with a four-part version number, the build date and notes for each locale. Each entry has a direct link such as [2.0.0.0](https://mailarchivepro.kirin.work/changelog/#v2.0.0.0).

The generator uses `locales/*.json` and `store.json` to render 21 static pages per language, FAQ and application JSON-LD, and a plain-text [llms.txt](https://mailarchivepro.kirin.work/llms.txt) summary per language. Keep the four unlimited desktop features separate from the metered operations when updating translations. The example prompts only copy text locally. This site never connects to a mailbox or a model.

Run with Python 3.10 or later. The generator uses only the standard library.

```sh
python build.py
python -m http.server 8794 --bind 127.0.0.1 --directory dist
```

Open [the local site](http://127.0.0.1:8794/). To run browser checks in another terminal with Node.js 22 or later, use `npm ci`, `npx playwright install chromium` and `npm test`.

### Reading pane comparisons

The [HTML email guide](https://mailarchivepro.kirin.work/email-rendering/) compares the bodies of four fictional MSG messages per language. Each pair in `assets/reading/` comes from the same local file, captured via classic Outlook's WordEditor and MailArchive Pro's WebView2 reading pane. The page aligns the body widths and preserves each renderer's aspect ratio. Check both layouts on desktop and mobile when replacing captures. Keep message files and private test data out of the site.

The development counts come from three runs of 100, 1,553 and 7,604 screenshot pairs with a completed check in both orders. They count comparisons, including segments of long messages. The separate 6,066-sample layout regression and follow-up checks do not contribute to the pair count. The public examples are separate from the test corpus.

### Cloudflare deployment

Workers Builds uses the repository root and the production branch `main`. Set the build command to `python build.py` and the deploy command to `npx wrangler deploy --assets ./dist`. The connected Worker supplies its name. The compatibility date and static asset settings live in `wrangler.jsonc`.

To check the deployment locally after building, run `npx wrangler deploy --name mailarchivepro-preview --assets ./dist --dry-run`. For a manual Cloudflare Pages upload, use the generated `build/mailarchivepro-site.zip`.

Each locale has 16 lossless WebP screenshots captured with synthetic data in the 2.0 development host. The captions in `media.json` follow the numeric filenames. The separate [animated AI example](https://mailarchivepro.kirin.work/#ai-demo) uses the fictional conversation in `demo.json`. The full text is available without JavaScript and with reduced motion enabled. Inter is distributed under the [SIL Open Font License](assets/Inter-LICENSE.txt).
