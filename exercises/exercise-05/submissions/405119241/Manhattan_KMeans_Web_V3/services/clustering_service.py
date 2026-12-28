from random import Random


def _initialize_centers(data, k, random_seed=None):
    rng = Random(random_seed)
    indices = rng.sample(range(len(data)), k)
    return [list(data[index]) for index in indices]


def _manhattan_distance(sample, center):
    return sum(abs(sample[j] - center[j]) for j in range(len(sample)))


def _assign_clusters(data, centers, distance_rows=None):
    labels = []

    for sample in data:
        distances = [
            _manhattan_distance(sample, center)
            for center in centers
        ]

        # min returns the first index when distances are equal.
        closest = min(range(len(centers)), key=distances.__getitem__)
        labels.append(closest)
        if distance_rows is not None:
            distance_rows.append(distances)

    return labels


def _calculate_centers(data, labels, k):
    groups = [[] for _ in range(k)]

    for sample, label in zip(data, labels):
        groups[label].append(sample)

    n_features = len(data[0])
    new_centers = []

    for index, group in enumerate(groups):
        if not group:
            raise ValueError(f"Cluster {index} is empty; its mean is undefined.")

        center = [
            sum(sample[j] for sample in group) / len(group)
            for j in range(n_features)
        ]
        new_centers.append(center)

    return new_centers


def _check_convergence(previous_labels, current_labels):
    return previous_labels == current_labels


def _run_iterations(data, k, random_seed=None, max_iterations=1000, trace=None):
    centers = _initialize_centers(data, k, random_seed)
    initial_centers = [center.copy() for center in centers]
    previous_labels = None
    seen_assignments = set()

    for iteration in range(1, max_iterations + 1):
        distance_rows = [] if trace is not None else None
        current_labels = _assign_clusters(data, centers, distance_rows)
        new_centers = _calculate_centers(data, current_labels, k)
        converged = _check_convergence(previous_labels, current_labels)

        # Record the actual calculations without changing the algorithm.
        if trace is not None:
            trace.append({
                "iteration": iteration,
                "centers_before": [center.copy() for center in centers],
                "distances": distance_rows,
                "labels": current_labels.copy(),
                "centers_after": [center.copy() for center in new_centers],
                "previous_labels": (None if previous_labels is None
                                    else previous_labels.copy()),
                "converged": converged,
            })

        # Only identical consecutive assignments count as convergence.
        if converged:
            return {
                "initial_centers": initial_centers,
                "labels": current_labels,
                "centers": new_centers,
                "iterations": iteration,
                "converged": True,
            }

        # A repeated non-consecutive assignment indicates a cycle.
        state = tuple(current_labels)
        if state in seen_assignments:
            raise RuntimeError("Clustering entered a cycle without converging.")

        seen_assignments.add(state)
        previous_labels = current_labels
        centers = new_centers

    raise RuntimeError(
        f"Clustering did not converge within {max_iterations} iterations."
    )


def execute(data, k, random_seed=None, max_iterations=1000, trace=None):
    # Dataset and k must satisfy the data service's validation contract.
    if type(max_iterations) is not int or max_iterations < 1:
        raise ValueError("max_iterations must be a positive integer.")

    if random_seed is not None and type(random_seed) is not int:
        raise TypeError("random_seed must be an integer or None.")

    return _run_iterations(data, k, random_seed, max_iterations, trace)
