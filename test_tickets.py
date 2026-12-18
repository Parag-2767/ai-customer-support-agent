
import unittest

from src.tickets import (
    create_ticket,
    update_ticket_status
)


class TestTicketCreation(unittest.TestCase):

    def test_duplicate_ticket_prevention(self):

        message = "TEST: My product arrived damaged."

        first_id = create_ticket(
            message,
            "complaint",
            "negative"
        )

        second_id = create_ticket(
            message,
            "complaint",
            "negative"
        )

        self.assertEqual(first_id, second_id)

        print("First ticket ID:", first_id)
        print("Second ticket ID:", second_id)

    def test_new_ticket_after_old_ticket_closed(self):

        message = "TEST: My product arrived damaged."

        first_id = create_ticket(
            message,
            "complaint",
            "negative"
        )

        update_ticket_status(first_id, "Closed")

        second_id = create_ticket(
            message,
            "complaint",
            "negative"
        )

        self.assertNotEqual(first_id, second_id)

        print("Closed ticket ID:", first_id)
        print("New ticket ID:", second_id)


if __name__ == "__main__":
    unittest.main(verbosity=2)
