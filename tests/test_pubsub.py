from app.realtime.channels import channel_for


def test_channel_name_is_stable():
    assert channel_for("payment.failed") == "events:payment.failed"
