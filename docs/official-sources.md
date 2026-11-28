# Official sources register

Checked on **28 Nov 2026** by web search. Government sites can't be reached from the build container,
so each fact was matched against government documents (PIB, Parliament replies, state department pages)
where the search returned them, and against news reports otherwise. Articles keep `verified: false` until
someone opens the official page itself; the checked ones now carry `last_checked: 2026-11-28`.

Status: ✅ confirmed by an official document · 🟡 confirmed by news / secondary sources only · ⚠️ sources disagree or outdated

## Facts the demo and the app rely on

| Topic | What Velan says | Status | Where it's confirmed | Official page to open |
|---|---|---|---|---|
| Crop insurance (PMFBY) premium | Farmer pays 2% kharif, 1.5% rabi, 5% commercial / horticulture | ✅ | [PIB document](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/aug/doc2025811604501.pdf) | https://pmfby.gov.in |
| PMFBY local loss reporting | Report within **72 hours** | ✅ | [Lok Sabha reply](https://eparlib.nic.in/bitstream/123456789/977813/1/AU3866.pdf): changed from 48 to 72 hours | https://pmfby.gov.in · helpline 14447 |
| TN samba / thaladi / pishanam insurance 2026-27 | Last date extended to **1 Dec 2026**; Farmer ID / Aadhaar-OTP relaxed for tenant farmers | 🟡 | [DT Next](https://www.dtnext.in/news/tamilnadu/tamil-nadu-farmers-get-relief-as-centre-eases-id-rule-for-crop-insurance), [superprep](https://www.superprep.io/current-affairs/tamil-nadu-extends-samba-paddy-crop-insurance-deadline-till-december-1-2026) | District collectorate press releases, e.g. [Tiruvallur](https://tiruvallur.nic.in/pr-840_30102025/) |
| Drip / sprinkler subsidy (TN) | Up to 100% for small and marginal farmers, 75% for others | ✅ | [TN Agriculture Budget 2025-26](https://tnhorticulture.tn.gov.in/site_assets/site-pdfs/budget_speech/TN-Agri-Budget-Speech-2025-26-ENGLISH-Full-Book.pdf) | https://tnhorticulture.tn.gov.in |
| Drip area limits | 2 ha (small / marginal), 5 ha (others) | 🟡 | [Asianet Newsable](https://newsable.asianetnews.com/gallery/business/how-to-apply-for-tamil-nadu-100-percent-micro-irrigation-subsidy-scheme-ajr-b4yd54g) | https://tnhorticulture.tn.gov.in |
| PM-KISAN | ₹6,000 a year in three ₹2,000 instalments; e-KYC compulsory; pensioners with ₹10,000+ excluded | ✅ | [PIB, Nov 2025](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251120700401.pdf) | https://pmkisan.gov.in |
| Solar pump (PM-KUSUM B) | Centre ~30%, state ~30%, farmer ~40% (loan can cover part) | ⚠️ | [PIB guidelines](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2023/may/doc202351191401.pdf) give 30/30/40; [MNRE page](https://mnre.gov.in/pradhan-mantri-kisan-urja-suraksha-evam-utthaan-mahabhiyaan-pm-kusum/) says the farmer pays at most 20% | https://pmkusum.tn.gov.in |
| Kisan Credit Card | 7% interest, 3% back on time → ~4%; ₹3 lakh limit, ₹5 lakh announced | ⚠️ | [PIB](https://pib.gov.in/PressReleasePage.aspx?PRID=2132139) says subvention stays on ₹3 lakh for 2025-26; ₹5 lakh is still "committed" | [RBI circular](https://www.rbi.org.in/scripts/FS_Notification.aspx?Id=13270) |
| KCC collateral-free limit | ₹2 lakh from Jan 2025 | 🟡 | News reports of the RBI change | https://www.rbi.org.in |
| Farm machinery subsidy (TN) | 50% SC / ST / small / marginal / women, 40% others, ceiling per machine | ✅ | [Agricultural Engineering Dept](https://aed.tn.gov.in/en/schemes/agricultural-mechanisation/sub-mission-on-agricultural-mechanisation) | https://aed.tn.gov.in |
| Farm power connection | Free farm power; seniority list; ~4 lakh waiting | 🟡 | [DT Next](https://www.dtnext.in/news/tamilnadu/pmk-welcomes-govts-move-to-provide-50k-free-farm-power-connections-urges-to-expedite-4-lakh-more) | TNPDCL section office |
| Old-age pension (TN) | ₹1,200 a month since Aug 2023 (₹200 Centre + ₹1,000 state at 60–79) | ✅ | [TN Commissionerate of Revenue Administration](https://cra.tn.gov.in/about_schemes.php) | https://cra.tn.gov.in |
| e-Sevai certificates | ₹60 service charge (community certificate); no official processing time found | ✅ fee / ⚠️ time | [TN IT Dept service list](https://it.tn.gov.in/en/node/162) | https://tnesevai.tn.gov.in · 1800 425 6000 |
| Cumbum grapes GI tag | Cumbum Panneer Thratchai got a GI tag in April 2023 | 🟡 | [Krishi Jagran](https://krishijagran.com/news/tamil-nadus-cumbum-grapes-secure-coveted-gi-tag/), [FreshPlaza](https://www.freshplaza.com/article/9520280/tamil-nadu-grapes-get-geographical-indication-tag/) | https://ipindia.gov.in (GI registry) |

## Pitch deck figures

| Slide | Old | Corrected | Source |
|---|---|---|---|
| Market | "~80 L [Figure to verify]" | **79.4 lakh** farm holdings in Tamil Nadu; **92.5%** small or marginal (62.2 L marginal + 11.2 L small) | Agriculture Census 2015-16 ([data.gov.in table](https://tn.data.gov.in/resource/number-operational-holdings-2015-16-2010-11-agricultural-census-2015-16-shb-2018)); state report at [des.tn.gov.in](https://des.tn.gov.in/sites/default/files/2024-01/Tenth%20AGC%20Phase%20-%20II%20Report%20-%20FINAL.pdf) |

## Still to check by hand (before calling anything "verified")

1. **PM-KUSUM farmer share:** 40% or 20%? Ask the TN Agricultural Engineering Department or read pmkusum.tn.gov.in.
2. **KCC ₹5 lakh:** read the RBI circular RBI/2025-26/193 to see which limit applies now.
3. **Samba insurance date:** a district collectorate notice for Theni and Madurai.
4. **Crop calendar timings** (`domains/farmer/calendar.json`): not checked yet. Compare against the TNAU Crop Production Guide at [agritech.tnau.ac.in](https://agritech.tnau.ac.in).
5. Nammalvar material: needs permission from the rights holders, as noted in the README.

## Farmer ID (AgriStack)

Added as `domains/farmer/knowledge/farmer_id_agristack.md`. Confirmed: Tamil Nadu's registry is Farmer Registry TN,
with a TNAU registration guide dated May 2026 ([PDF](https://agritech.tnau.ac.in/pdf/விவசாயி%20பதிவுசெய்யும்%20செயல்முறை%20–%20Farmer%20Registry%20TN%20மொபைல்%20செயலியில்%20(1).pdf));
about 31 lakh TN Farmer IDs by July 2025 ([Lok Sabha reply](https://eparlib.sansad.in/bitstream/123456789/2996885/1/AU310_EyQz8b.pdf)).
Not confirmed: exactly which schemes require it in Tamil Nadu this season, so the article tells farmers to ask.
Portal to check by hand: https://tnfr.agristack.gov.in/
