from sqlalchemy.orm import Session

from pharma_supplier.db.models.robot import Robot
from pharma_supplier.schemas.robot import RobotCreate


class RobotRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, data: RobotCreate) -> Robot:
        robot = Robot(**data.model_dump(mode="json"))
        self._session.add(robot)
        self._session.commit()
        self._session.refresh(robot)
        return robot

    def get(self, robot_id: int) -> Robot | None:
        return self._session.get(Robot, robot_id)

    def delete(self, robot_id: int) -> bool:
        robot = self.get(robot_id)
        if robot is None:
            return False
        self._session.delete(robot)
        self._session.commit()
        return True