# MailArchive Pro

Open OST and PST archives without Outlook. Reading individual MSG and EML files offline is always free. MailArchive Pro processes mail on your Windows PC and opens source files read-only.

Version 1.3 adds Attachment Center. Find attachments across a mailbox, combine file types and search filters, and save selected files with your own names and folders.

**[Get the Windows app on Microsoft Store](https://apps.microsoft.com/detail/9nf5ljnfhjbg)** · [Website](https://mailarchivepro.kirin.work/) · [FAQ](https://mailarchivepro.kirin.work/faq/) · [What’s new](https://mailarchivepro.kirin.work/changelog/)

![MailArchive Pro displaying an example email with a table, an image and an attachment](assets/en-US-5.webp)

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
| [Export any message you can view in an OST or PST](https://mailarchivepro.kirin.work/email-export/) | MSG, EML or PDF | MSG, EML or PDF |
| View and search OST or PST folders | First 20 regular messages per folder | All messages |
| [List and search mailbox attachments](https://mailarchivepro.kirin.work/attachment-center/) | All eligible attachments | Same as Free |
| Open and save files in Attachment Center | Fixed first 20 eligible attachments per mailbox | All eligible attachments |

Conversion, repair, standalone MSG and EML reading, and exporting messages you can view are permanently free. A one-time in-app purchase unlocks reading, searching and exporting all messages for life. There is no subscription or monthly or annual fee. The regular US price is **US$9.99**. Local pricing and promotions appear at checkout. [Compare features](https://mailarchivepro.kirin.work/pricing/).

The same lifetime purchase removes the Attachment Center limit. Supported individual attachments can be up to 150 MiB. Each of the ten languages has ten screenshots shared with the Store listing, using synthetic sample data.

Conversion works with locally cached data in supported files. Repair writes verified messages and their readable attachments to a new PST. Some damaged items may be unrecoverable. Installation, components and Store license checks may require internet access. [Privacy](https://mailarchivepro.kirin.work/privacy/)

## About this repository

This repository contains the public website and feedback forms. The Windows application is distributed separately through Microsoft Store. For the open-source command-line converter, see [OST2PST](https://github.com/Hyper-Beast/OST2PST).

The site is available in [English](https://mailarchivepro.kirin.work/), [简体中文](https://mailarchivepro.kirin.work/zh-cn/), [繁體中文](https://mailarchivepro.kirin.work/zh-tw/), [日本語](https://mailarchivepro.kirin.work/ja-jp/), [한국어](https://mailarchivepro.kirin.work/ko-kr/), [Deutsch](https://mailarchivepro.kirin.work/de-de/), [Français](https://mailarchivepro.kirin.work/fr-fr/), [Italiano](https://mailarchivepro.kirin.work/it-it/), [Español](https://mailarchivepro.kirin.work/es-es/) and [Português](https://mailarchivepro.kirin.work/pt-br/).

### Build and preview

This repository is the authoritative website source. Before starting or resuming changes, run
`git fetch origin`, compare your branch with `origin/main`, and preserve any local edits while
incorporating newer remote changes. Build and test here; generated publishing archives and
copies in other projects are snapshots, not the starting point for future website work.

Add new versions to `changelog.json` with a four-part version number, the build date and notes for each locale. Each entry has a direct link such as [1.2.7.0](https://mailarchivepro.kirin.work/changelog/#v1.2.7.0).

Run with Python 3.10 or later. The generator uses only the standard library.

```sh
python build.py
python -m http.server 8794 --bind 127.0.0.1 --directory dist
```

Open [the local site](http://127.0.0.1:8794/). To run browser checks in another terminal with Node.js 22 or later, use `npm ci`, `npx playwright install chromium` and `npm test`.

### Cloudflare deployment

Workers Builds uses the repository root and the production branch `main`. Set the build command to `python build.py` and the deploy command to `npx wrangler deploy --assets ./dist`. The connected Worker supplies its name. The compatibility date and static asset settings live in `wrangler.jsonc`.

To check the deployment locally after building, run `npx wrangler deploy --name mailarchivepro-preview --assets ./dist --dry-run`. For a manual Cloudflare Pages upload, use the generated `build/mailarchivepro-site.zip`.

The screenshots use synthetic sample data. Inter is distributed under the [SIL Open Font License](assets/Inter-LICENSE.txt).
