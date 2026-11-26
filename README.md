# LeanInfoTheory Blueprint

This repository publishes the HTML and PDF Blueprint generated from [LeanInfoTheory](https://github.com/serhatemrecoban/LeanInfoTheory). The source project owns the content. The `site/` directory contains the current landing page and the versioned editions.

## Publish a reviewed site

Select **Publish the LeanInfoTheory Blueprint** in GitHub Actions and run it on `main` with **publish** unchecked. The workflow checks that the landing page and current edition identify LeanInfoTheory’s latest public release. It checks local HTML links and the versioned PDFs, packages the entire `site/` directory, and reports the SHA-256 of `artifact.tar` in the run summary. Download the `github-pages` artifact to review it.

To deploy, run the same workflow on the same commit with **publish** checked and enter the rehearsed TAR digest in **rehearsed_tar_sha256**. GitHub Pages must use **GitHub Actions** as its build source. The workflow compares the Git trees of all historical editions with the last successful Pages deployment, preserving their paths and contents when updating the landing page.
