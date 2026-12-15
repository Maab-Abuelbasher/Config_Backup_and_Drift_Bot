from notify import send_diff

send_diff("test-sw", "+snmp-server community TESTSECRET RO\n-hostname old\n+hostname new")
send_diff("test-sw", "+line\n" * 1000)