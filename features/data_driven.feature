@ui @data
Feature: Data-driven tests from external data sources
  The same scenarios run with test data fetched from Excel, a database (SQLite)
  and Redis. Switching the source only changes one word in the Examples table.

  @regression
  Scenario Outline: Login with the "<user_key>" user from <source>
    Given I am on the login page
    And I load the "<user_key>" user from the "<source>" data source
    When I log in with the loaded user
    Then the login result should match the expected result

    @excel
    Examples: Excel workbook (test_data/test_data.xlsx)
      | source | user_key    |
      | excel  | standard    |
      | excel  | locked      |
      | excel  | invalid     |

    @database
    Examples: SQLite database (test_data/test_data.db)
      | source | user_key    |
      | sqlite | standard    |
      | sqlite | locked      |
      | sqlite | performance |

    @redis
    Examples: Redis
      | source | user_key    |
      | redis  | standard    |
      | redis  | invalid     |
      | redis  | problem     |

  @regression @e2e
  Scenario Outline: Checkout with a customer loaded from <source>
    Given I am logged in as the "standard" user from the "<source>" data source
    When I add "Sauce Labs Fleece Jacket" to the cart
    And I open the cart
    And I proceed to checkout
    And I fill the checkout information with the "<customer>" customer from the "<source>" data source
    And I continue the checkout
    And I finish the checkout
    Then I should see the order confirmation "Thank you for your order!"

    @excel
    Examples: Excel
      | source | customer |
      | excel  | default  |

    @database
    Examples: Database
      | source   | customer |
      | database | karachi  |

    @redis
    Examples: Redis
      | source | customer |
      | redis  | intl     |

  @regression @database
  Scenario: Every user stored in the database gets the expected login result
    Then every user in the "sqlite" data source should get the expected login result
