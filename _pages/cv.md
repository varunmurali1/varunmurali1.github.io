---
title: "Curriculum Vitae"
permalink: /cv/
redirect_from:
  - /resume
---

## Academic appointments

- **Assistant Professor**, Electrical & Computer Engineering, Texas A&M University, College Station, TX
- **Postdoctoral Researcher**, GRASP Laboratory, University of Pennsylvania (with Prof. Vijay Kumar)

## Education

- **Ph.D.**, Aeronautical and Astronautical Engineering, Massachusetts Institute of Technology, 2023
- **M.S.**, Computer Science (specialization in Perception), 2016
- **M.S.**, Electrical and Computer Engineering, 2016
- **B.Eng. (Hons.)**, Electronics and Communications Engineering with a year in industry, 2013

## Industry experience

- **Computer Scientist**, SRI Computer Vision Technology Group, Princeton Junction, NJ · Sep 2016 – Aug 2017
- **Student Research Associate**, SRI Computer Vision Technology Group, Princeton Junction, NJ · May 2016 – Aug 2016
- **Professional Intern**, BMW AG, Munich, Germany · Jul 2014 – Aug 2014
- **Undergraduate Engineer**, Dynamic Load Monitoring, Southampton, UK · Aug 2011 – Jul 2012

## Workshop organization

- Novel Approaches for Precision Agriculture and Forestry with Autonomous Robots, ICRA 2025
- Perception and Control for Fast and Agile Super-Vehicles, RSS 2020
- Perception and Control for Fast and Agile Super-Vehicles, RSS 2019

## Publications

<ol class="cv-pubs" reversed>
{%- assign pubs = site.publications | sort: "year" | reverse -%}
{%- for p in pubs %}
  <li>{{ p.authors | replace: site.data.profile.name, '<strong>Varun Murali</strong>' }}. <a href="{{ p.url | relative_url }}">{{ p.title }}</a>. <em>{{ p.venue }}</em>, {{ p.year }}{% include acceptance.html pub=p style="cv" %}.</li>
{%- endfor %}
</ol>
