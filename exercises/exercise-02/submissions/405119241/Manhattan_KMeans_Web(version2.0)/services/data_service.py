from math import isfinite


def _receive_data(data):
    if not isinstance(data, (list, tuple)):
        raise TypeError("Dataset must be a list or tuple of samples.")

    received_data = []

    for index, sample in enumerate(data):
        if not isinstance(sample, (list, tuple)):
            raise TypeError(f"Sample {index} must be a list or tuple.")

        received_data.append(list(sample))

    return received_data


def _validate_parameters(data, k, n_features):
    if type(n_features) is not int or n_features < 1:
        raise ValueError("n_features must be a positive integer.")

    if not data:
        raise ValueError("Dataset cannot be empty.")

    if type(k) is not int or not 1 <= k <= len(data):
        raise ValueError(f"K must be an integer between 1 and {len(data)}.")


def _validate_features(data, n_features):
    for index, sample in enumerate(data):
        if len(sample) != n_features:
            raise ValueError(
                f"Sample {index} has {len(sample)} features; "
                f"expected {n_features}."
            )


def _validate_values(data):
    for row_index, sample in enumerate(data):
        for feature_index, value in enumerate(sample):
            if type(value) not in (int, float):
                raise TypeError(
                    f"Sample {row_index}, feature {feature_index}: "
                    "expected an integer or float."
                )

            if isinstance(value, float) and not isfinite(value):
                raise ValueError(
                    f"Sample {row_index}, feature {feature_index}: "
                    "value must be finite."
                )


def execute(data, k, n_features):
    received_data = _receive_data(data)
    _validate_parameters(received_data, k, n_features)
    _validate_features(received_data, n_features)
    _validate_values(received_data)

    return received_data
