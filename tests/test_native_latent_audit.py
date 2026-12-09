"""Native calibration receipts must not imply serving quality."""
from calibrate_native import latent_serving_audit


def test_teacher_only_latents_cannot_look_like_serving():
    out = latent_serving_audit({"teacher_latent_rows_peak": 4, "serving_latent_prefix_eligible": False})
    assert out == {"teacher_latent_rows_peak": 4, "serving_latent_prefix_eligible": False,
                   "latent_serving_status": "teacher_only_latents"}


def test_raw_only_is_valid_and_serving_eligible_is_not_promoted():
    assert latent_serving_audit({"teacher_latent_rows_peak": 0,
                                 "serving_latent_prefix_eligible": False})["latent_serving_status"] == "raw_only"
    assert latent_serving_audit({"teacher_latent_rows_peak": 4,
                                 "serving_latent_prefix_eligible": True})["latent_serving_status"] == "serving_eligible_unverified"


def test_old_or_malformed_worker_cannot_claim_eligibility():
    for row in ({"nll": 1.0}, {"teacher_latent_rows_peak": True, "serving_latent_prefix_eligible": True},
                {"teacher_latent_rows_peak": -1, "serving_latent_prefix_eligible": False}):
        out = latent_serving_audit(row)
        assert out == {"teacher_latent_rows_peak": None, "serving_latent_prefix_eligible": None,
                       "latent_serving_status": "unverified_worker"}


def test_serving_prefix_audit_requires_opt_in_echo_and_finite_loss():
    import pytest
    from calibrate_native import serving_prefix_nll

    for row in ({"nll": 1.0}, {"teacher_prefix_policy": "experimental", "nll": 1.0},
                {"teacher_prefix_policy": "serving", "nll": float("inf")},
                {"teacher_prefix_policy": "serving", "nll": True}):
        with pytest.raises(ValueError):
            serving_prefix_nll(row)
    assert serving_prefix_nll({"teacher_prefix_policy": "serving", "nll": 1.25}) == 1.25
