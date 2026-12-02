@ui @cart
Feature: Shopping cart
  As a logged-in customer
  I want to manage the products in my cart
  So that I only buy what I need

  Background:
    Given I am logged in as "standard_user"

  @smoke
  Scenario: Add a single product to the cart
    When I add "Sauce Labs Backpack" to the cart
    Then the cart badge should show "1"
    And the button for "Sauce Labs Backpack" should read "Remove"

  @regression
  Scenario: Add several products and review the cart
    When I add the following products to the cart:
      | product                 |
      | Sauce Labs Backpack     |
      | Sauce Labs Bike Light   |
      | Sauce Labs Bolt T-Shirt |
    Then the cart badge should show "3"
    When I open the cart
    Then I should be on the cart page
    And the cart should contain the following products:
      | product                 |
      | Sauce Labs Backpack     |
      | Sauce Labs Bike Light   |
      | Sauce Labs Bolt T-Shirt |

  @regression
  Scenario: Remove a product from the products page
    When I add "Sauce Labs Onesie" to the cart
    And I remove "Sauce Labs Onesie" from the cart
    Then the cart badge should not be displayed
    And the button for "Sauce Labs Onesie" should read "Add to cart"

  @regression
  Scenario: Remove a product inside the cart
    When I add "Sauce Labs Backpack" to the cart
    And I add "Sauce Labs Fleece Jacket" to the cart
    And I open the cart
    And I remove "Sauce Labs Backpack" from the cart
    Then the cart should contain 1 item
    And the cart badge should show "1"

  @regression
  Scenario: Continue shopping keeps the cart
    When I add "Sauce Labs Bike Light" to the cart
    And I open the cart
    And I continue shopping
    Then I should be on the products page
    And the cart badge should show "1"
