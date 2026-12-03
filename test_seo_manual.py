from app.seo_metrics import analyze_page


sample_html = """
<html>
<head>
    <title>Complete Guide to Website Analytics and SEO Optimization</title>
    <meta name="description"
          content="Learn how website analytics helps businesses improve SEO, understand visitors, and make better marketing decisions with useful insights.">
</head>
<body>
    <h1>Website Analytics Guide</h1>

    <img src="image1.jpg" alt="Website analytics dashboard">
    <img src="image2.jpg">
</body>
</html>
"""

results = analyze_page(sample_html)

for metric, result in results.items():
    print(f"\n{metric.upper()}")
    print("-" * 40)

    for key, value in result.items():
        print(f"{key}: {value}")

