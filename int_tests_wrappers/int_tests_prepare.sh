#!/bin/bash

# start this file from the zabbix_int repo

# Composer >= 2.9 blocks packages with security advisories,
# and the old PHPUnit required by env-ctrl is one of them
export COMPOSER_POLICY_ADVISORIES_BLOCK=0

# rm -rf /tmp/*.dump
rm -rf /tmp/*

env-ctrl -down

# copy cfg for agent 2
cp ${PWD}/src/go/conf/zabbix_agent2.conf ${PWD}/conf/zabbix_agent2.conf

# copy cfg and binary for testAgentJsonProtocol test
cp ${PWD}/conf/zabbix_agentd.conf ${PWD}/conf/zabbix_agentd_3.0.conf
cp ${PWD}/sbin/zabbix_agentd ${PWD}/sbin/zabbix_agentd_3.0

env-ctrl -up
env-ctrl -pit

if [ ! -f ui/tests/vendor/autoload.php ]; then
	echo "ERROR: ui/tests/vendor is missing, check the Composer output above" >&2
	exit 1
fi

env-ctrl -pp
