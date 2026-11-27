# LeanInfoTheory Blueprint

[Read the LeanInfoTheory Blueprint](https://serhatemrecoban.github.io/LeanInfoTheory-Blueprint/) to browse and search the mathematical statements in the latest release. Each entry links to its Lean API declaration and source. The v0.3.0 edition includes 918 entries in 77 supported modules and a [complete PDF](https://serhatemrecoban.github.io/LeanInfoTheory-Blueprint/v0.3.0/blueprint.pdf).

The [LeanInfoTheory source project](https://github.com/serhatemrecoban/LeanInfoTheory/tree/master/blueprint) maintains the mathematical text and generator. This repository serves the generated files from `site/`.

## Publish a reviewed site

Select **Publish the LeanInfoTheory Blueprint** in GitHub Actions and run it on `main` with **publish** unchecked. The workflow checks that the landing page and current edition identify LeanInfoTheory’s latest public release. It checks local HTML links and the versioned PDFs, packages the entire `site/` directory, and reports the SHA-256 of `artifact.tar` in the run summary. Download the `github-pages` artifact to review it.

To deploy, run the same workflow on the same commit with **publish** checked and enter the rehearsed TAR digest in **rehearsed_tar_sha256**. GitHub Pages must use **GitHub Actions** as its build source. The workflow compares the Git trees of all historical editions with the last successful Pages deployment, preserving their paths and contents when updating the landing page.
