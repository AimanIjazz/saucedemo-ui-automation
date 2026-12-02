@ui @inventory
Feature: Product catalogue
  As a logged-in customer
  I want to browse, sort and find products
  So that I can choose what to buy

  Background:
    Given I am logged in as "standard_user"

  @smoke
  Scenario: Catalogue shows all products
    Then I should see 6 products
    And every product should show a name, a price and an add-to-cart button

  @regression
  Scenario Outline: Sort products by <sort_option>
    When I sort products by "<sort_option>"
    Then the products should be sorted by <field> in <direction> order

    Examples:
      | sort_option         | field | direction  |
      | Name (A to Z)       | name  | ascending  |
      | Name (Z to A)       | name  | descending |
      | Price (low to high) | price | ascending  |
      | Price (high to low) | price | descending |

  @regression @search
  Scenario Outline: Find products by keyword "<keyword>"
    When I filter the products by keyword "<keyword>"
    Then <count> products should match
    And every matching product name should contain "<keyword>"

    Examples:
      | keyword   | count |
      | Sauce     | 5     |
      | T-Shirt   | 2     |
      | jacket    | 1     |
      | Bike      | 1     |

  @regression
  Scenario: Product details match the catalogue
    When I open the product "Sauce Labs Backpack"
    Then I should be on the product details page
    And the product details page should show "Sauce Labs Backpack"
    And the product price should match the catalogue price
    When I go back to the products
    Then I should be on the products page
