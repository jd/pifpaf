# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
# implied.
# See the License for the specific language governing permissions and
# limitations under the License.
import getpass
import logging
import os

from pifpaf import drivers

LOG = logging.getLogger(__name__)


class MariaDBDriver(drivers.Driver):
    def _setUp(self):
        super(MariaDBDriver, self)._setUp()
        self.socket = os.path.join(self.tempdir, "mariadb.socket")
        datadir = os.path.join(self.tempdir, "data")
        tempdir = os.path.join(self.tempdir, "tmp")
        os.mkdir(datadir)
        os.mkdir(tempdir)

        mariadb_user_to_use = getpass.getuser()

        self._exec(["mariadb-install-db",
                    "--no-defaults",
                    "--datadir=" + datadir])
        self._exec(["mariadbd",
                    "--no-defaults",
                    "--tmpdir=" + tempdir,
                    "--datadir=" + datadir,
                    "--socket=" + self.socket,
                    "--skip-networking",
                    "--skip-grant-tables",
                    "--user=%s" % mariadb_user_to_use],
                   wait_for_line="mariadbd: ready for connections.",
                   path=["/usr/libexec"])
        self._exec(["mariadb",
                    "--no-defaults",
                    "-S", self.socket,
                    "-e", "CREATE DATABASE pifpaf;"])
        self.putenv("MYSQL_UNIX_PORT", self.socket)
        self.url = "mariadb://root@localhost/pifpaf?unix_socket=" + self.socket
        self.putenv("URL", self.url)
