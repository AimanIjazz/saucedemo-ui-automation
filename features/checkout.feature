@ui @checkout
Feature: Checkout (form submission)
  As a customer with products in my cart
  I want to submit my details and place the order
  So that my products are shipped to me

  Background:
    Given I am logged in as "standard_user"
    And I add the following products to the cart:
      | product               |
      | Sauce Labs Backpack   |
      | Sauce Labs Bike Light |
    And I open the cart
    And I proceed to checkout

  @smoke @e2e
  Scenario: Complete an order end-to-end
    When I fill the checkout information with first name "Ali", last name "Raza" and postal code "54000"
    And I continue the checkout
    Then I should be on the checkout overview page
    And the overview should list the following products:
      | product               |
      | Sauce Labs Backpack   |
      | Sauce Labs Bike Light |
    And the item total should equal the sum of the product prices
    And the order total should equal the item total plus tax
    When I finish the checkout
    Then I should be on the checkout complete page
    And I should see the order confirmation "Thank you for your order!"
    When I return to the products page
    Then the cart badge should not be displayed

  @regression @negative @validation
  Scenario Outline: Checkout form validation - <case>
    When I fill the checkout information with first name "<first>", last name "<last>" and postal code "<postal>"
    And I continue the checkout
    Then I should see the checkout error "<error>"
    And I should be on the checkout information page

    Examples:
      | case                | first | last | postal | error                          |
      | missing first name  |       | Raza | 54000  | Error: First Name is required  |
      | missing last name   | Ali   |      | 54000  | Error: Last Name is required   |
      | missing postal code | Ali   | Raza |        | Error: Postal Code is required |
      | all fields empty    |       |      |        | Error: First Name is required  |
