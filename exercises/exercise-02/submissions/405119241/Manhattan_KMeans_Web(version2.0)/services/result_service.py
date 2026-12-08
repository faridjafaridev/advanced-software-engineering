def _collect_members(data, labels, k):
    if len(data) != len(labels):
        raise ValueError("Each sample must have exactly one cluster label.")

    clusters = {index: [] for index in range(k)}

    for sample, label in zip(data, labels):
        if type(label) is not int or label not in clusters:
            raise ValueError(f"Invalid cluster label: {label}")

        clusters[label].append(list(sample))

    return clusters


def _format_results(clusters, clustering_result):
    # Round final centers for presentation only, not for calculations.
    centers = [
        [round(value, 3) for value in center]
        for center in clustering_result["centers"]
    ]

    return {
        "initial_centers": [
            list(center) for center in clustering_result["initial_centers"]
        ],
        "clusters": clusters,
        "centers": centers,
        "labels": list(clustering_result["labels"]),
        "iterations": clustering_result["iterations"],
        "converged": clustering_result["converged"],
    }


def execute(data, clustering_result):
    labels = clustering_result["labels"]
    k = len(clustering_result["centers"])

    clusters = _collect_members(data, labels, k)

    return _format_results(clusters, clustering_result)


def display_results(result):
    print("========== INITIAL CENTERS ==========\n")

    for index, center in enumerate(result["initial_centers"]):
        print(f"Center {index}: {center}")

    print("\n========== FINAL CLUSTERS ===========\n")

    for index, members in result["clusters"].items():
        print(f"Cluster {index}:")

        for sample in members:
            print(f"    {sample}")

        center = result["centers"][index]
        formatted_center = ", ".join(f"{value:.3f}" for value in center)

        print(f"\n    Final center: [{formatted_center}]")
        print(f"    Total members: {len(members)}\n")

    print("========== SUMMARY ==================\n")
    print(f"Total samples: {len(result['labels'])}")
    print(f"Total clusters: {len(result['clusters'])}")
    print(f"Iterations: {result['iterations']}")

    converged = "Yes" if result["converged"] else "No"
    print(f"Converged: {converged}")
