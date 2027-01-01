# drift

Written by `tools/scraper/mods_refresh.py`. Do not edit it by hand: the
next refresh overwrites the sections it ran, and deletes the file when
there is nothing left to say. It carries no timestamp on purpose, so a
month that finds the same drift as the last changes no file and opens no
pull request.

## canaries

the SUTD hosts nothing else in this run fetches. Every other step is a canary for its own host and fails loudly when it goes; this covers what is left, which is virtualtour.sutd.edu.sg - asked for every tile data/venues names, not its front page. REPORTS ONLY, and never fails the run

```
0/26 panorama tiles still served

The virtual tour is not serving 26 of the 26 tiles `panoScenes` names, so the 360 panel draws nothing for those rooms. Nothing else in this run fetches that host, so this is the only place it shows up:
- `cohort_classroom` -> HTTP 404
- `auditorium_level_1` -> HTTP 404
- `auditorium_level_2` -> HTTP 404
- `root_cove` -> HTTP 404
- `aerial_arena` -> HTTP 404
- `fab_lab_level_1_entrance` -> HTTP 404
- `fab_lab_level_1_3d_printers` -> HTTP 404
- `fab_lab_level_1_assembly_space` -> HTTP 404
- `fab_lab_level_2_maker_space` -> HTTP 404
- `fab_lab_level_2_electronics_lab` -> HTTP 404
- `fab_lab_level_2_laser_cutting_room` -> HTTP 404
- `dance_studio` -> HTTP 404
- `gym` -> HTTP 404
- `indoor_sports_hall` -> HTTP 404
- `antique_house` -> HTTP 404
- `campus_centre` -> HTTP 404
- `hostel_hostel_room` -> HTTP 404
- `hostel_kitchen` -> HTTP 404
- `hostel_meeting_room` -> HTTP 404
- `hostel_recreation_room` -> HTTP 404
- `library_level_1_lounge_area_near_lift` -> HTTP 404
- `library_level_1_materials_collection` -> HTTP 404
- `library_level_2_green_steps_area` -> HTTP 404
- `library_level_3_near_discussion_booths` -> HTTP 404
- `track_and_field` -> HTTP 404
- `pool` -> HTTP 404
```

## minors

each minor against its own page. REPORTS ONLY - the requirements are prose, and the repo expands 'any HASS elective' into a real list

```
10 minors in the repo, gathered 2026-07-23

  INDEX UNREACHABLE  https://www.sutd.edu.sg/education/undergraduate/minors/  (HTTPStatusError)
  Cannot tell whether SUTD added or dropped a minor this run.
  minor-aai      UNREACHABLE  https://www.sutd.edu.sg/esd/education/undergraduate/minors/analytics-and-ai/
  minor-ai       UNREACHABLE  https://www.sutd.edu.sg/istd/education/undergraduate/minors/ai/
  minor-cs       UNREACHABLE  https://www.sutd.edu.sg/istd/education/undergraduate/minors/cs/
  minor-dai      UNREACHABLE  https://www.sutd.edu.sg/istd/education/undergraduate/minors/dai
  minor-dts      UNREACHABLE  https://www.sutd.edu.sg/hass/education/undergraduate/minors/design-technology-and-society-minor/
  minor-dh       UNREACHABLE  https://www.sutd.edu.sg/hass/education/undergraduate/minors/digital-humanities-minor/
  minor-hi       UNREACHABLE  https://www.sutd.edu.sg/epd/education/undergraduate/minor-programmes/healthcare-informatics-minor/
  minor-hcd      UNREACHABLE  https://www.sutd.edu.sg/hass/education/undergraduate/minors/human-centred-design-minor/
  minor-pbm      UNREACHABLE  https://www.sutd.edu.sg/hass/education/undergraduate/minors/psychology-business-management-minor/
  minor-sbd      UNREACHABLE  https://www.sutd.edu.sg/smt/education/undergraduate/minors/

11 thing(s) need a look, across 10 records and 0 published pages.
Read the page before editing data/minors.json. The requirements are prose, and a code appearing on a page is not always a requirement - it can be an example, or a prerequisite of one.
```

## prereqs

prerequisites against each mod's own page. Reports; `propose` is what acts on it

```
AGREES      0
NONE LISTED 0  (page says none, record says none)
NO PAGE     399: ['01.018', '01.019', '01.020', '01.101', '01.102', '01.104', '01.106', '01.107', '01.115', '01.116', '01.117', '01.119', '01.400', '01.401', '02.001', '02.002', '02.003', '02.005', '02.101', '02.102', '02.103', '02.104', '02.105', '02.106', '02.107', '02.108', '02.109', '02.110', '02.111', '02.112', '02.113', '02.114', '02.115', '02.116', '02.118', '02.119', '02.120', '02.121', '02.122', '02.123', '02.124', '02.125', '02.126', '02.127', '02.128', '02.129', '02.130', '02.131', '02.132', '02.133', '02.134', '02.135', '02.136', '02.137', '02.138', '02.139', '02.140', '02.141', '02.142', '02.143', '02.144', '02.145', '02.146', '02.147', '02.148', '02.149', '02.150', '02.151', '02.152', '02.153', '02.154', '02.156', '02.157', '02.158', '02.159', '02.161', '02.162', '02.163', '02.164', '02.165', '02.166', '02.167', '02.168', '02.169', '02.170', '02.171', '02.172', '02.173', '02.174', '02.175', '02.176', '02.177', '02.178', '02.179', '02.180', '02.181', '02.182', '02.183', '02.184', '02.201', '02.202', '02.203', '02.204', '02.205', '02.206', '02.207', '02.208', '02.209', '02.210', '02.211', '02.212', '02.213', '02.214', '02.215', '02.216', '02.217', '02.218', '02.219', '02.220', '02.221', '02.222', '02.223', '02.224', '02.225', '02.226', '02.227', '02.228', '02.229', '02.230', '02.231', '02.302', '02.303', '02.501', '02.502', '02.521', '02.522', '02.528', '02.541', '02.542', '02.546', '02.548', '02.563', '02.565', '02.XFER', '03.007', '03.007A', '03.007B', '10.001', '10.002', '10.004', '10.005', '10.007', '10.008', '10.009', '10.010', '10.013', '10.014', '10.015', '10.016', '10.017', '10.018', '10.019', '10.020', '10.022', '10.023', '10.024', '10.025', '10.026', '10.027', '10.028', '20.013', '20.099', '20.101', '20.102', '20.103', '20.111', '20.112', '20.201', '20.202', '20.203', '20.211', '20.212', '20.213', '20.221', '20.222', '20.223', '20.224', '20.301', '20.302', '20.303', '20.304', '20.305', '20.306', '20.307', '20.309', '20.311', '20.312', '20.313', '20.314', '20.316', '20.317', '20.318', '20.319', '20.320', '20.321', '20.322', '20.323', '20.500', '20.501', '20.502', '20.511', '20.512', '20.514', '20.515', '20.521', '20.522', '20.524', '20.525', '20.527', '20.528', '20.529', '20.530', '20.533', '20.534', '20.535', '20.590', '30.001', '30.002', '30.007', '30.100', '30.101', '30.102', '30.103', '30.104', '30.105', '30.106', '30.107', '30.108', '30.109', '30.110', '30.111', '30.113', '30.114', '30.115', '30.117', '30.119', '30.120', '30.123', '30.200', '30.201', '30.202', '30.203', '30.204', '30.205', '30.206', '30.207', '30.208', '30.303', '30.316', '30.501', '30.502', '30.504', '30.505', '30.506', '30.508', '30.509', '30.510', '30.580', '30.590', '30.591', '30.801', '30.901', '40.000', '40.001', '40.002', '40.003', '40.004', '40.005', '40.006', '40.007', '40.008', '40.009', '40.011', '40.012', '40.014', '40.015', '40.016', '40.017', '40.018', '40.019', '40.230', '40.240', '40.242', '40.244', '40.246', '40.250', '40.252', '40.260', '40.270', '40.280', '40.302', '40.303', '40.305', '40.306', '40.316', '40.317', '40.318', '40.319', '40.320', '40.321', '40.322', '40.323', '40.324', '40.325', '40.510', '40.520', '40.530', '40.540', '40.590', '40.612', '40.651', '40.652', '40.720', '40.721', '40.751', '40.752', '40.840', '50.001', '50.002', '50.003', '50.004', '50.005', '50.006', '50.007', '50.012', '50.016', '50.017', '50.020', '50.021', '50.033', '50.034', '50.035', '50.037', '50.038', '50.039', '50.040', '50.041', '50.042', '50.043', '50.044', '50.045', '50.046', '50.047', '50.050', '50.051', '50.052', '50.053', '50.054', '50.055', '50.056', '50.057', '50.500', '50.510', '50.511', '50.530', '50.570', '50.571', '50.572', '50.573', '50.574', '50.590', '60.001', '60.002', '60.003', '60.004', '60.005', '60.006', '60.008', '60.009', '60.010', '60.011', '99.504', '99.999', '99.999', '99.999', '99.999', '99.999', '99.999', '99.999', '99.999', '99.999', '99.999', '99.999', '99.999', '99.999', '99.999', '99.999', '99.999', '99.999']

RECORD ADDS WHAT THE PAGE OMITS (0) - the page prints a
Prerequisite heading with nothing under it, and the record names one:

DIFFERS (0) - read the sentence, do not apply blindly:

OR ON THE PAGE, NO TREE IN THE RECORD (0):
```

## propose

reads the two reports with a model and edits data/mods where the page supports it. Every proposal is validated against the quoted page text before it is written

```
## proposed edits

Read by nothing.

### prerequisites

Nothing to propose: no mod record disagrees with its page.

### minors

Nothing to propose: no minor page names a code its record lacks.
```
