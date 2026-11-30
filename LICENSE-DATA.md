# Data licence: Creative Commons Attribution 4.0 International (CC BY 4.0)

The data that Global Robot Index writes itself is licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
([legal code](https://creativecommons.org/licenses/by/4.0/legalcode)). This covers:

- `review/`: evidence packets (`facts.json`, `view.json`, `viewer-check.json`) and the records of
  the independent reviews;
- `registry/`: the source inventory and upstream monitoring results;
- `spec/` and `docs/`: the package format and the documentation;
- the fields of `robots/*/manifest.json` that GRI adds: component groups, explode vectors, rest
  poses, variant labels, limitations, configurator options, verification and provenance.

You may share and adapt this data for any purpose, including commercially, as long as you give
credit, link to the licence and say if you changed it. Suggested credit:

> Data: Global Robot Index (globalrobotindex.com), CC BY 4.0

On a web page, a link to the robot's page on globalrobotindex.com is the preferred credit, for
example:

```html
<a href="https://globalrobotindex.com/en/robots/unitree-g1">Unitree G1 on Global Robot Index</a>
```

**Not covered:** the robot geometry and the source files it comes from. Those belong to the robot
makers and publishers and keep their own licences (`robots/<slug>/LICENSE`, and each manifest's
`license_info` and `provenance`). The toolkit's source code is under the Apache License 2.0
(`LICENSE`).
