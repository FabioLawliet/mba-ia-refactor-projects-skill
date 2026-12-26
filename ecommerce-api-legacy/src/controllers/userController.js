class UserController {
  constructor(userService) {
    this.userService = userService;
  }

  delete = async (req, res) => {
    await this.userService.deleteUser(req.params.id);
    res.send('Usuário deletado, junto com suas matrículas e pagamentos.');
  };
}

module.exports = UserController;
