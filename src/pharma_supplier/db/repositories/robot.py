from sqlalchemy.orm import Session

from pharma_supplier.db.models.robot import Robot
from pharma_supplier.schemas.robot import RobotCreate


class RobotRepository:
    """
    Data access layer for :class:`Robot` entities.

    Encapsulates persistence logic so that callers (services, API routes)
    do not interact with the SQLAlchemy session directly.

    Parameters
    ----------
    session : sqlalchemy.orm.Session
        Active database session used for all operations. The repository
        does not create or close the session; its lifecycle is managed by
        the caller.

    Attributes
    ----------
    _session : sqlalchemy.orm.Session
        The session bound to this repository instance.

    Notes
    -----
    Each write method commits the transaction immediately. If you need to
    group several operations into a single transaction, consider moving
    the commit responsibility to a unit-of-work or service layer.
    """

    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, data: RobotCreate) -> Robot:
        """
        Create and persist a new robot.

        Parameters
        ----------
        data : RobotCreate
            Validated payload containing the fields for the new robot_id
            (robot_id, url, etc.).

        Returns
        -------
        Robot
            The newly created robot, refreshed from the database so
            that server-generated values (e.g. ``robot_id``) are
            populated.

        Raises
        ------
        sqlalchemy.exc.IntegrityError
            If the insert violates a database constraint.
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any other database-related reason.
        """

        robot = Robot(**data.model_dump(mode="json"))
        self._session.add(robot)
        self._session.commit()
        self._session.refresh(robot)
        return robot

    def get(self, robot_id: int) -> Robot | None:
        """
        Query a robot by its robot_id.

        Parameters
        ----------
        robot_id : int
            The id of the product to be queried.

        Returns
        -------
        Robot or None
            The robot queried in case it exists and None otherwise.

        Raises
        ------
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any database-related reason.
        """

        return self._session.get(Robot, robot_id)

    def delete(self, robot_id: int) -> bool:
        """
        Delete a robot.

        Parameters
        ----------
        robot_id : int
            The id of the robot that'll be deleted.

        Returns
        -------
        bool
            True in case a successful deletion and False if id does not exist or deletion fails.

        Raises
        ------
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any database-related reason.
        """

        robot = self.get(robot_id)
        if robot is None:
            return False
        self._session.delete(robot)
        self._session.commit()
        return True